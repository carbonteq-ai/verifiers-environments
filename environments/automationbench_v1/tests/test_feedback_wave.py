import sqlite3
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from threading import Barrier

import pytest

from automationbench_v1.calibration.feedback_authoring import build_feedback_authoring_batches
from automationbench_v1.calibration.feedback_wave import claim, initialize, record, release, status
from automationbench_v1.capture import canonical_json


def inventory(count=10):
    rows = [
        {
            "task": f"simple.task{index:02}",
            "domain": "simple",
            "split": "reserved" if index == 0 else "unclassified",
            "request": "Process the named contact.",
            "tools": ["airtable_create_record"],
            "scoring_manifest_sha256": "a" * 64,
        }
        for index in range(count)
    ]
    return {"batches": build_feedback_authoring_batches(rows)}


def test_ten_concurrent_workers_receive_distinct_twice_readable_assignments(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(), 1)
    barrier = Barrier(10)

    def acquire(index):
        barrier.wait(timeout=10)
        return claim(path, f"worker-{index}")

    with ThreadPoolExecutor(max_workers=10) as pool:
        assignments = list(pool.map(acquire, range(10)))
    assert all(assignments)
    assert len({item.task for item in assignments}) == 10
    assert len({item.claim for item in assignments}) == 10
    assert claim(path, "overflow-worker") is None
    initialize(path, inventory(), 1)
    for item in assignments:
        assert claim(path, item.worker) == item
        assert set(item.packet) == {
            "task",
            "domain",
            "split",
            "request",
            "tools",
            "scoring_manifest_sha256",
        }


def test_released_claim_cannot_overwrite_reassigned_evidence(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    old = claim(path, "worker-a")
    release(path, old.worker, old.claim, old.task, "worker stopped")
    new = claim(path, "worker-b")
    assert new.task == old.task and new.claim != old.claim
    receipt = {
        "task": old.task,
        "schema_version": 1,
        "status": "public_controls_passed",
        "packet_sha256": sha256(canonical_json(new.packet).encode()).hexdigest(),
        "draft_sha256": "a" * 64,
        "controls_sha256": "b" * 64,
        "review_sha256": "c" * 64,
        "cases": [{"name": "first write", "passed": True}],
    }
    with pytest.raises(ValueError, match="no longer active"):
        record(path, old.worker, old.claim, receipt)
    with pytest.raises(ValueError, match="packet"):
        record(path, new.worker, new.claim, {**receipt, "packet_sha256": "d" * 64})
    native = {
        "schema_version": 1,
        "scope": "public_synthetic_native_effects",
        "task": receipt["task"],
        "packet_sha256": receipt["packet_sha256"],
        "effect_suite_sha256": "e" * 64,
        "status": "failed",
        "cases": [{"passed": False}],
    }
    with pytest.raises(ValueError, match="native effect receipt"):
        record(path, new.worker, new.claim, {**receipt, "native_effects": native})
    record(path, new.worker, new.claim, receipt)
    record(path, new.worker, new.claim, receipt)
    attempts = status(path)[0]["attempts"]
    assert [entry["state"] for entry in attempts] == ["released", "recorded"]
    assert attempts[1]["evidence"] == receipt


def test_refuses_mutated_inventory_and_a_different_valid_wave(tmp_path):
    path = tmp_path / "wave.sqlite"
    original = inventory(12)
    initialize(path, original, 1)
    with pytest.raises(ValueError, match="different batch"):
        initialize(path, original, 2)
    original["batches"][0]["tasks"][0]["request"] = "Changed request"
    with pytest.raises(ValueError, match="canonical"):
        initialize(path, original, 1)


def test_deferred_task_keeps_packet_bound_effect_evidence(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    digest = sha256(canonical_json(assignment.packet).encode()).hexdigest()
    effects = {
        "schema_version": 1,
        "scope": "public_synthetic_native_effects",
        "task": assignment.task,
        "packet_sha256": digest,
        "effect_suite_sha256": "d" * 64,
        "status": "passed",
        "cases": [{"passed": True}],
    }
    deferred = {
        "task": assignment.task,
        "status": "deferred",
        "reason": "no authoritative policy",
        "packet_sha256": digest,
        "native_effects": effects,
    }
    bad = {
        **deferred,
        "packet_sha256": "f" * 64,
        "native_effects": {**effects, "packet_sha256": "f" * 64},
    }
    with pytest.raises(ValueError, match="claimed inventory"):
        record(path, "author", assignment.claim, bad)
    record(path, "author", assignment.claim, deferred)
    assert status(path)[0]["attempts"][0]["evidence"] == deferred


def action_receipt(assignment, *, mixed=False):
    binding = {
        "schema_version": 1,
        "task": assignment.task,
        "split": assignment.packet["split"],
        "packet_sha256": sha256(canonical_json(assignment.packet).encode()).hexdigest(),
        "draft_sha256": "a" * 64,
        "review_sha256": "b" * 64,
    }

    def case(name, kind, status, pending):
        outcome = {
            "follow_up": {
                "status": status,
                "pending": pending,
                "attempted": [],
                "acknowledged": [],
            }
        }
        return {
            "name": name,
            "passed": True,
            "expected": outcome,
            "observed": outcome,
            "expected_next_kind": kind,
            "next_action": {"kind": kind},
        }

    return {
        **binding,
        "status": "public_controls_passed",
        "controls_sha256": "c" * 64,
        "cases": [{"name": "ordinary write", "passed": True}] if mixed else [],
        "action_controls": {
            **binding,
            "status": "public_action_controls_passed",
            "scope": "synthetic_action_controls_only",
            "controls_sha256": "d" * 64,
            "positive_cases": ["observed targets"],
            "contrast_cases": ["missing evidence"],
            "cases": [
                case("observed targets", "action", "pending", ["rec_example"]),
                case("missing evidence", "read", "unresolved", []),
            ],
        },
    }


@pytest.mark.parametrize("mixed", [False, True], ids=["action-only", "mixed"])
def test_composite_action_receipt_records_on_the_existing_queue(tmp_path, mixed):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    receipt = action_receipt(assignment, mixed=mixed)
    if not mixed:
        # A terminal omission may still recommend the pending action.
        nested = receipt["action_controls"]
        subsequent = {**nested["cases"][0], "name": "pending at stop"}
        nested["cases"].append(subsequent)
        nested["positive_cases"].append(subsequent["name"])
        nested["contrast_cases"] = [subsequent["name"]]
    record(path, "author", assignment.claim, receipt)
    record(path, "author", assignment.claim, receipt)
    assert status(path)[0]["attempts"][0]["evidence"] == receipt


def completion_receipt(assignment):
    receipt = action_receipt(assignment, mixed=True)
    nested = receipt["action_controls"]
    missing, acknowledged = nested["cases"]
    missing.update(
        expected={},
        observed={},
        expected_next_kind="complete_write",
        next_action={
            "kind": "complete_write",
            "tool": "airtable_create_record",
            "known_arguments": {"name": "Ada"},
        },
        expected_completions={"airtable_create_record": "missing"},
        observed_completions={"airtable_create_record": "missing"},
    )
    acknowledged.update(
        expected={},
        observed={},
        expected_next_kind="unmapped",
        next_action={"kind": "unmapped"},
        expected_completions={"airtable_create_record": "acknowledged"},
        observed_completions={"airtable_create_record": "acknowledged"},
    )
    return receipt


def test_completion_positive_and_acknowledged_contrast_record(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    receipt = completion_receipt(assignment)
    published = []

    record(path, "author", assignment.claim, receipt, publish=lambda: published.append(True))

    assert published == [True]
    assert status(path)[0]["attempts"][0]["evidence"] == receipt


@pytest.mark.parametrize(
    ("case_index", "updates"),
    [
        (0, {"observed_completions": {"airtable_create_record": "acknowledged"}}),
        (
            0,
            {
                "expected_completions": {"different_writer": "missing"},
                "observed_completions": {"different_writer": "missing"},
            },
        ),
        (
            1,
            {
                "expected_completions": {"different_writer": "acknowledged"},
                "observed_completions": {"different_writer": "acknowledged"},
            },
        ),
        (0, {"next_action": {"kind": "verify_write"}, "expected_next_kind": "verify_write"}),
    ],
)
def test_completion_receipt_rejects_unverified_or_unsupported_outcomes(tmp_path, case_index, updates):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    receipt = completion_receipt(assignment)
    receipt["action_controls"]["cases"][case_index].update(updates)

    with pytest.raises(ValueError, match="action control receipt"):
        record(path, "author", assignment.claim, receipt, publish=lambda: pytest.fail("published"))
    assert status(path)[0]["attempts"][0]["state"] == "active"


def test_matching_composite_labels_cannot_reclassify_a_reserved_claim(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    assert assignment.packet["split"] == "reserved"
    receipt = action_receipt(assignment, mixed=True)
    receipt["split"] = receipt["action_controls"]["split"] = "development"

    with pytest.raises(ValueError, match="evidence split"):
        record(path, "author", assignment.claim, receipt)

    assert status(path)[0]["attempts"][0]["state"] == "active"


@pytest.mark.parametrize("defer", [False, True])
def test_reserved_receipt_cannot_claim_replay_qualification(tmp_path, defer):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    receipt = (
        {"task": assignment.task, "status": "deferred", "reason": "Missing policy"}
        if defer
        else action_receipt(assignment, mixed=True)
    )
    receipt["qualification"] = "development_replay_qualified"
    with pytest.raises(ValueError, match="claimed scoring availability"):
        record(path, "author", assignment.claim, receipt)


def test_existing_unscored_deferral_reopens_for_public_authoring(tmp_path):
    path = tmp_path / "wave.sqlite"
    row = {**inventory(1)["batches"][0]["tasks"][0], "scoring_manifest_sha256": None}
    batches = {"batches": build_feedback_authoring_batches([row])}
    initialize(path, batches, 1)
    with sqlite3.connect(path) as legacy:
        legacy.execute("UPDATE tasks SET deferred_reason = 'no_installed_scoring_manifest'")
    assert claim(path, "author") is None

    initialize(path, batches, 1)

    assignment = claim(path, "author")
    assert assignment.packet == row
    receipt = action_receipt(assignment, mixed=True)
    with pytest.raises(ValueError, match="claimed scoring availability"):
        record(path, "author", assignment.claim, receipt)
    record(path, "author", assignment.claim, {**receipt, "qualification": "public_unscored"})
    assert status(path)[0]["attempts"][0]["state"] == "recorded"


@pytest.mark.parametrize(
    "broken",
    [
        {"task": "simple.other"},
        {"packet_sha256": "e" * 64},
        {"draft_sha256": "e" * 64},
        {"review_sha256": "e" * 64},
        {"controls_sha256": "bad digest"},
        {"status": "public_action_controls_failed"},
        {"cases": [{"name": "failed", "passed": False}]},
        {"positive_cases": ["missing evidence"]},
        {"contrast_cases": []},
        {"contrast_cases": ["observed targets"]},
        {"contrast_cases": ["unreported case"]},
    ],
)
def test_mixed_receipt_rejects_unbound_or_incomplete_action_controls(tmp_path, broken):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    receipt = action_receipt(assignment, mixed=True)
    receipt["action_controls"].update(broken)

    with pytest.raises(ValueError, match="action control receipt"):
        record(path, "author", assignment.claim, receipt)
    assert status(path)[0]["attempts"][0]["state"] == "active"


def test_action_only_receipt_requires_both_the_composite_and_action_cases(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    receipt = action_receipt(assignment)
    nested = receipt.pop("action_controls")
    with pytest.raises(ValueError, match="public control receipt or explicit defer"):
        record(path, "author", assignment.claim, nested)
    with pytest.raises(ValueError, match="public control receipt needs passing cases"):
        record(path, "author", assignment.claim, receipt)
    with pytest.raises(ValueError, match="action control receipt"):
        record(path, "author", assignment.claim, {**receipt, "action_controls": None})
