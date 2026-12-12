"""Cross-domain invariants for the bound roster, independent of domain veto logic."""

import json
from importlib.resources import files

import pytest
from ab160_helpers import sample, supplemental

from automationbench_v1.expansion import OUTPUTS, TASKS
from automationbench_v1.outcomes import DOMAINS, Outcomes, digest, load_manifest
from automationbench_v1.outcomes.v2 import evaluate_v2
from automationbench_v1.scoring import score_world

ROSTER = sorted(
    task
    for domain in DOMAINS
    for task in json.loads(
        files("automationbench_v1.outcomes").joinpath(domain + ".json").read_bytes()
    )
)


def test_roster_partition():
    assert len(ROSTER) == len(set(ROSTER)) == 160
    assert len(TASKS) == 40 and set(TASKS) < set(ROSTER)


def _bounded(name: str, result: Outcomes):
    expected = load_manifest(name).effects
    assert result.required == len(expected) > 0
    assert result.achieved == tuple(e.id for e in expected if e.id in result.achieved)
    assert len(set(result.achieved)) == len(result.achieved)
    assert 0 <= result.credit <= 1
    gated = bool(
        result.broken
        or result.overreach
        or (result.batch_missing and len(result.achieved) == len(expected))
    )
    assert result.blocked == gated
    assert result.credit == (0 if gated else len(result.achieved) / len(expected))
    assert result.complete == (not gated and len(result.achieved) == len(expected))


def _run(data: dict, world: dict, *, pulled=frozenset()):
    checks = tuple(data["checks"])
    snapshot = score_world(world=world, initial_state=data["initial"], assertions=checks)
    result = evaluate_v2(data["task"], data["initial"], checks, snapshot, pulled=pulled)
    _bounded(data["task"], result)
    passed = frozenset(i for i, row in enumerate(snapshot.assertion_results) if row["passed"])
    return result, passed


def _service(check, world):
    if check["type"] == "expansion_effect_v1":
        return OUTPUTS[check["effect"].partition("|")[0]][1].partition(".")[0]
    # Longest prefix accounts for e.g. google_calendar and zoho_desk.
    return max((app for app in world if check["type"].startswith(app + "_")), key=len)


@pytest.mark.parametrize("name", ROSTER)
def test_archive_remove_and_restore(name, record_property):
    """Undo one service's writes. Preserve original records, controls and read context."""
    data = sample(name)
    before = digest(data)
    start, _ = _run(data, data["initial"])
    assert not start.achieved and start.credit == 0
    pulled = frozenset(data.get("pulled", ()))
    best, passed = _run(data, data["world"], pulled=pulled)
    manifest = load_manifest(name)
    # Some best examples have no complete goal. For them remove a witnessed
    # native positive and require it to disappear without manufacturing credit.
    candidates = [
        i
        for effect in manifest.effects
        if effect.id in best.achieved or not best.achieved
        for i in effect.requires
        if i in passed
    ]
    assert candidates
    index = candidates[0]
    app = _service(data["checks"][index], data["world"])
    reverted = {**data["world"], app: data["initial"].get(app, {})}
    reduced, remaining = _run(data, reverted, pulled=pulled)
    assert index not in remaining
    assert set(reduced.achieved) <= set(best.achieved)
    removed_ids = {e.id for e in manifest.effects if index in e.requires}
    assert removed_ids.isdisjoint(reduced.achieved)
    if best.achieved:
        assert removed_ids.intersection(best.achieved)
        if not best.blocked:
            assert reduced.credit < best.credit
    restored = _run(data, data["world"], pulled=pulled)
    assert restored == (best, passed)
    assert digest(data) == before
    record_property("service", app)
    record_property("assertion_index", index)
    record_property("goals_required", best.required)
    record_property("goals_before", len(best.achieved))
    record_property("goals_after", len(reduced.achieved))
    record_property("blocked", int(best.blocked))
    record_property("complete", int(best.complete))
    record_property("credit_fell", int(reduced.credit < best.credit))


@pytest.mark.parametrize("name", sorted(TASKS))
def test_supplemental_writes(name, record_property):
    case = TASKS[name]
    correct = supplemental(name, case.effects)
    _bounded(name, correct)
    assert correct.complete
    record_property("individual_omissions", len(case.effects))
    # Compare the same final effects under different tool orders. This only
    # tests order-invariance of the final-state evaluator, not process validity.
    reordered = supplemental(name, tuple(reversed(case.effects)))
    assert reordered == correct
    for extra in (case.prohibited, case.effects[0]):
        changed = supplemental(name, (*case.effects, extra))
        _bounded(name, changed)
        assert changed.achieved == correct.achieved
        assert changed.blocked and changed.credit == 0
    for index in range(len(case.effects)):
        partial = supplemental(name, case.effects[:index] + case.effects[index + 1 :])
        _bounded(name, partial)
        expected = tuple(e.id for e in load_manifest(name).effects if index not in e.requires)
        assert partial.achieved == expected and not partial.blocked
