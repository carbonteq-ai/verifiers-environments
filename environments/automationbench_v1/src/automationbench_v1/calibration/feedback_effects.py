"""Run author-supplied synthetic write effects against the native simulator."""

import argparse
import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from automationbench.rubric.registry import AssertionRegistry

from ..capture import canonical_json, collect_local_evidence
from ..limited_tools import AutomationBenchLimitedToolset, AutomationBenchLimitedToolsetConfig
from ..simulation import simulated_setup, world_clock_base
from ..tools import AutomationBenchState
from ..turn_rewards import tool_result_failed
from ..world_codec import dump_world, load_world
from .feedback_authoring import FeedbackAuthoringItem, TaskIdentity


class EffectModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class NativeCheck(EffectModel):
    before: StrictBool
    assertion: dict


class SimulatorCall(EffectModel):
    tool: str
    arguments: dict[str, object]


class EffectCase(EffectModel):
    name: Annotated[str, Field(min_length=1, max_length=160)]
    calls: Annotated[list[SimulatorCall], Field(min_length=1, max_length=30)]
    expected: dict[str, StrictBool]


class EffectSuite(EffectModel):
    schema_version: Literal[1]
    task: TaskIdentity
    initial_state: dict
    checks: Annotated[dict[str, NativeCheck], Field(min_length=1, max_length=30)]
    cases: Annotated[list[EffectCase], Field(min_length=2, max_length=12)]

    @model_validator(mode="after")
    def paired_outcomes(self):
        if len({case.name for case in self.cases}) != len(self.cases):
            raise ValueError("effect case names must be unique")
        if any(case.expected.keys() != self.checks.keys() for case in self.cases):
            raise ValueError("each effect case must state every expected check")
        if {all(case.expected.values()) for case in self.cases} != {True, False}:
            raise ValueError("effect controls require a positive and a negative on the same world")
        if all(check.before for check in self.checks.values()):
            raise ValueError("at least one check must change in the positive case")
        return self


def observations(state: dict, checks: dict[str, NativeCheck]) -> dict[str, bool]:
    world = load_world(state)
    return {name: AssertionRegistry.check(world, check.assertion) for name, check in checks.items()}


def replay_case(
    case: EffectCase, packet: FeedbackAuthoringItem, initial: dict, clock, checks: dict
) -> dict:
    state = AutomationBenchState(
        world=deepcopy(initial),
        capture_actions=True,
        deterministic_world=True,
        world_clock=clock.isoformat(),
    )
    tools = AutomationBenchLimitedToolset(
        AutomationBenchLimitedToolsetConfig(
            allowed_tools=packet.tools,
        )
    )
    tools._inert_state = state
    calls = []
    for step in case.calls:
        with collect_local_evidence() as captured:
            try:
                result = tools.invoke(step.tool, **step.arguments)
                accepted = not tool_result_failed(result)
            except (TypeError, ValueError, KeyError, AttributeError):
                accepted = False
        if len(captured) != 1:
            raise ValueError(f"{step.tool} did not emit a single native action receipt")
        effect = captured[0]["action"]
        calls.append(
            {
                "tool": step.tool,
                "accepted": accepted,
                "state_changed": effect["before_digest"] != effect["after_digest"],
                "action_receipt_sha256": sha256(canonical_json(captured[0]).encode()).hexdigest(),
            }
        )
    actual = observations(state.world, checks)
    return {
        "name": case.name,
        "expected": case.expected,
        "actual": actual,
        "passed": case.expected == actual,
        "calls": calls,
        "final_world_sha256": sha256(canonical_json(state.world).encode()).hexdigest(),
    }


def check_effects(packet: FeedbackAuthoringItem, encoded: bytes) -> dict:
    suite = EffectSuite.model_validate_json(encoded)
    if suite.task != packet.task:
        raise ValueError("effect controls must name the packet task")
    if {call.tool for case in suite.cases for call in case.calls} - set(packet.tools):
        raise ValueError("effect controls use a tool absent from the public packet")
    clock = world_clock_base(suite.initial_state)
    with simulated_setup(suite.initial_state, clock):
        world = load_world(suite.initial_state)
    world.meta.current_time = clock
    initial = dump_world(world)
    before = observations(initial, suite.checks)
    if before != {name: check.before for name, check in suite.checks.items()}:
        raise ValueError("effect controls do not match their declared initial checks")
    cases = [replay_case(case, packet, initial, clock, suite.checks) for case in suite.cases]
    return {
        "schema_version": 1,
        "scope": "public_synthetic_native_effects",
        "task": packet.task,
        "packet_sha256": sha256(
            canonical_json(packet.model_dump(mode="json")).encode()
        ).hexdigest(),
        "effect_suite_sha256": sha256(encoded).hexdigest(),
        "initial_world_sha256": sha256(canonical_json(initial).encode()).hexdigest(),
        "initial_checks": before,
        "status": "passed" if all(case["passed"] for case in cases) else "failed",
        "cases": cases,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", required=True, type=Path)
    parser.add_argument("--suite", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    receipt = check_effects(
        FeedbackAuthoringItem.model_validate_json(args.packet.read_bytes()), args.suite.read_bytes()
    )
    args.output.write_text(json.dumps(receipt, indent=2) + "\n")
    return 0 if receipt["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
