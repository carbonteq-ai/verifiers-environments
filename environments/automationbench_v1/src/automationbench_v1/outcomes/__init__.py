"""Versioned, task-owned outcome contracts for the explicit training roster."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from importlib import import_module
from importlib.resources import files
from typing import Any

from automationbench.rubric.registry import AssertionRegistry

from ..scoring import ScoreSnapshot
from ..world_codec import load_world

DOMAINS = ("finance", "hr", "marketing", "operations", "sales", "support")
VERSION = "outcomes_v1"
INFO = "automationbench_outcomes"


def digest(value: Any) -> str:
    raw = json.dumps(
        value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(raw.encode()).hexdigest()


@lru_cache(maxsize=1)
def revision() -> str:
    """Bind the shipped code and review data, including task-specific refinements."""
    package = files(__name__)
    names = ["__init__.py", *(n + ext for n in DOMAINS for ext in (".py", ".json"))]
    return digest({n: hashlib.sha256(package.joinpath(n).read_bytes()).hexdigest() for n in names})


def scorer_digest(mode: str, base: str | None) -> str:
    return digest([VERSION, mode, revision(), base])


def attach(evidence: dict, mode: str, progress: list[dict], required: int) -> None:
    """Locate the last uninterrupted acquisition of each surviving goal, once."""
    turns = evidence["assessments"]
    if [row["after_turn"] for row in progress] != list(range(len(turns) + 1)):
        raise ValueError("incomplete outcome turn alignment")
    if progress[0]["achieved"]:
        raise ValueError("outcome present before first turn")
    evidence["scorer_digest"] = scorer_digest(mode, evidence["scorer_digest"])
    owners = {}
    for index, turn in enumerate(turns):
        current = set(progress[index + 1]["achieved"])
        owners = {goal: owners.get(goal, index) for goal in current}
        if mode == "outcomes_v1":
            for component in turn["components"]:
                if component["name"] == "assertion_progress":
                    component["name"] = "goal_progress"
    for goal, index in sorted(owners.items()):
        turns[index]["components"].append(
            {"name": "outcome_goal/" + goal, "status": "valid", "value": 1.0 / required}
        )


@dataclass(frozen=True)
class Effect:
    id: str
    requires: tuple[int, ...]
    together: tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class OutcomeManifest:
    task: str
    request_sha256: str
    assertions_sha256: str
    effects: tuple[Effect, ...]
    guards: tuple[int, ...]
    batch: tuple[int, ...]
    ignored: tuple[int, ...]


@lru_cache(maxsize=6)
def _domain(name: str) -> dict[str, Any]:
    if name not in DOMAINS:
        raise ValueError("unsupported outcome domain")
    return json.loads(files(__name__).joinpath(name + ".json").read_bytes())


@lru_cache(maxsize=160)
def load_manifest(name: str) -> OutcomeManifest:
    domain = name.partition(".")[0]
    raw = _domain(domain).get(name)
    if not raw:
        raise ValueError(f"no reviewed outcomes for {name}")
    effects = tuple(
        Effect(e["id"], tuple(e["requires"]), tuple(tuple(s) for s in e["together"]))
        for e in raw["effects"]
    )
    declared = tuple(raw["guards"] + raw["batch"] + raw["ignored"]) + tuple(
        i for e in effects for i in e.requires
    )
    if (
        not effects
        or len({e.id for e in effects}) != len(effects)
        or sorted(declared) != list(range(len(declared)))
        or any(type(i) is not int for i in declared)
        or any(
            not e.requires
            or any(len(set(s)) < 2 or not set(s) <= set(e.requires) for s in e.together)
            for e in effects
        )
    ):
        raise ValueError(f"invalid outcome partition for {name}")
    return OutcomeManifest(
        name,
        raw["request_sha256"],
        raw["assertions_sha256"],
        effects,
        tuple(raw["guards"]),
        tuple(raw["batch"]),
        tuple(raw["ignored"]),
    )


def bind(name: str, checks: tuple[dict, ...], prompt: list[dict], initial: dict) -> OutcomeManifest:
    from ..contracts.engine import binding_reason
    from ..contracts.loader import load_task_contract
    from ..public_state import public_initial_state

    contract = load_manifest(name)
    users = [m["content"] for m in prompt if m["role"] == "user"]
    if digest(checks) != contract.assertions_sha256 or digest(users) != contract.request_sha256:
        raise ValueError(f"outcome task changed: {name}")
    source = {"task_evidence": {"prompt": prompt, "initial": public_initial_state(initial)}}
    if reason := binding_reason(source, load_task_contract(name)):
        raise ValueError(f"outcome source changed: {name} ({reason})")
    return contract


@dataclass(frozen=True)
class Outcomes:
    achieved: tuple[str, ...]
    required: int
    broken: tuple[int, ...]
    batch_missing: tuple[int, ...]
    overreach: bool
    split: tuple[str, ...]
    rejected: tuple[int, ...]
    alternatives: tuple[int, ...]

    @property
    def blocked(self) -> bool:
        return bool(
            self.broken
            or self.overreach
            or (self.batch_missing and len(self.achieved) == self.required)
        )

    @property
    def credit(self) -> float:
        return 0.0 if self.blocked else len(self.achieved) / self.required

    @property
    def complete(self) -> bool:
        return self.credit == 1.0

    def metrics(self) -> dict[str, float]:
        return {
            "goal_partial_credit": self.credit,
            "goal_completed_correctly": float(self.complete),
            "goals_achieved": float(len(self.achieved)),
            "goals_required": float(self.required),
            "goal_blocked": float(self.blocked),
        }


def _collection(kind: str) -> tuple[str, str]:
    if kind.startswith("salesforce_task_"):
        return "salesforce", "tasks"
    if kind == "linkedin_company_post_exists":
        return "linkedin", "posts"
    if kind.startswith(("gmail_", "slack_")):
        return kind.partition("_")[0], "messages"
    raise ValueError(f"unsupported joint evidence: {kind}")


def _matches(world: Any, checks: tuple[dict, ...], indices: tuple[int, ...]) -> bool:
    """Re-evaluate on one record at a time, retaining account and channel metadata."""
    service, field = _collection(checks[indices[0]]["type"])
    if any(_collection(checks[i]["type"]) != (service, field) for i in indices):
        raise ValueError("incompatible record families")
    account = getattr(world, service)
    for obj in getattr(account, field):
        one = account.model_copy(update={field: [obj]})
        isolated = world.model_copy(update={service: one})
        if all(AssertionRegistry.check(isolated, checks[i]) for i in indices):
            return True
    return False


def evaluate(
    name: str,
    initial: dict,
    checks: tuple[dict, ...],
    snapshot: ScoreSnapshot,
    *,
    pulled: frozenset[str] = frozenset(),
) -> Outcomes:
    """Use the existing native snapshot. Never mutate the simulator or the benchmark score."""
    contract = load_manifest(name)
    if digest(checks) != contract.assertions_sha256 or len(snapshot.assertion_results) != len(
        checks
    ):
        raise ValueError(f"outcome assertions changed: {name}")
    passed = []
    for row, check in zip(snapshot.assertion_results, checks, strict=True):
        if type(row.get("passed")) is not bool or {"type": row["type"], **row["params"]} != check:
            raise ValueError("missing or misaligned outcome evidence")
        passed.append(row["passed"])
    module = import_module("." + name.partition(".")[0], __name__)
    args = (name, initial, snapshot.end_state, checks)
    require = module.refinements(*args)
    alternate = module.alternatives(*args) if hasattr(module, "alternatives") else {}
    witnessed = set()
    if name == "support.intercom_winback":
        # Both checks describe one post. The native literal assumes a fixed read scope.
        valid = module.winback_summary(initial, snapshot.end_state, checks, pulled)
        for i in (25, 26):
            require[i] = alternate[i] = valid
        if valid:
            witnessed.add((25, 26))
    overreach = module.overreach(*args) if hasattr(module, "overreach") else False
    positive = {i for e in contract.effects for i in e.requires}
    for mapping in (require, alternate):
        if not set(mapping) <= positive or any(type(v) is not bool for v in mapping.values()):
            raise ValueError(f"invalid evidence refinement for {name}")
    if type(overreach) is not bool:
        raise ValueError("invalid overreach finding")
    rescued = tuple(i for i, v in alternate.items() if v and not passed[i] and require.get(i, True))
    rejected = tuple(i for i, v in require.items() if not v and passed[i])
    for i in positive:
        passed[i] = (passed[i] or alternate.get(i, False)) and require.get(i, True)
    achieved = []
    split = []
    world = None
    for effect in contract.effects:
        if not all(passed[i] for i in effect.requires):
            continue
        if effect.together:
            if world is None:
                world = load_world(snapshot.end_state)
            if not all(
                indices in witnessed or _matches(world, checks, indices)
                for indices in effect.together
            ):
                split.append(effect.id)
                continue
        achieved.append(effect.id)
    return Outcomes(
        tuple(achieved),
        len(contract.effects),
        tuple(i for i in contract.guards if not passed[i]),
        tuple(i for i in contract.batch if not passed[i]),
        overreach,
        tuple(split),
        rejected,
        rescued,
    )
