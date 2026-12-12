"""Opt-in research evaluator. Never changes the shipped V1 scorer or its digest."""

from __future__ import annotations

import hashlib
from dataclasses import replace
from functools import lru_cache
from importlib import import_module
from importlib.resources import files
from typing import Any

from ..scoring import ScoreSnapshot
from . import DOMAINS, Outcomes, digest, evaluate, load_manifest, revision


@lru_cache(maxsize=1)
def revision_v2() -> str:
    package = files("automationbench_v1.outcomes")
    names = ["v2.py", *(f"v2_{d}.py" for d in DOMAINS)]
    return digest(
        [
            revision(),
            {n: hashlib.sha256(package.joinpath(n).read_bytes()).hexdigest() for n in names},
        ]
    )


def evaluate_v2(
    name: str,
    initial: dict[str, Any],
    checks: tuple[dict[str, Any], ...],
    snapshot: ScoreSnapshot,
    *,
    pulled: frozenset[str] = frozenset(),
) -> Outcomes:
    """Add necessary semantic conditions, preserving original outcome IDs and guards."""
    base = evaluate(name, initial, checks, snapshot, pulled=pulled)
    manifest = load_manifest(name)
    domain = name.partition(".")[0]
    if domain not in DOMAINS:
        raise ValueError("unknown domain")
    module = import_module(f".v2_{domain}", __package__)
    args = (name, initial, snapshot.end_state, checks)
    conditions = module.refinements(*args)
    allowed = {i for goal in manifest.effects for i in goal.requires}
    if not isinstance(conditions, dict) or any(
        type(i) is not int or i not in allowed or type(v) is not bool for i, v in conditions.items()
    ):
        raise ValueError(f"invalid extra evidence for {name}")
    violation = module.overreach(*args) if hasattr(module, "overreach") else False
    if type(violation) is not bool:
        raise ValueError(f"invalid overreach for {name}")
    failed = {i for i, v in conditions.items() if not v}
    removed = {e.id for e in manifest.effects if failed.intersection(e.requires)}
    rejected = {
        i for i in failed if snapshot.assertion_results[i]["passed"] or i in base.alternatives
    }
    return replace(
        base,
        achieved=tuple(k for k in base.achieved if k not in removed),
        overreach=base.overreach or violation,
        rejected=tuple(sorted(set(base.rejected) | rejected)),
        alternatives=tuple(i for i in base.alternatives if i not in failed),
    )
