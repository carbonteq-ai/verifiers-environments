"""Run author-supplied synthetic write effects against the native simulator."""

import argparse
import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, StrictBool, model_validator

from automationbench.rubric.registry import AssertionRegistry

from ..capture import canonical_json, collect_local_evidence
from ..feedback_identity import ResultPath, result_identity, result_value
from ..limited_tools import AutomationBenchLimitedToolset, AutomationBenchLimitedToolsetConfig
from ..simulation import simulated_setup, world_clock_base
from ..tools import AutomationBenchState
from ..turn_rewards import tool_result_failed
from ..world_codec import dump_world, load_world
from .feedback_authoring import FeedbackAuthoringItem, TaskIdentity
from .feedback_effect_expectations import validate_expectations


class EffectModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


StepName = Annotated[str, Field(pattern=r"^[a-zA-Z][a-zA-Z0-9_-]{0,63}$")]


class ResultArgument(EffectModel):
    call: StepName
    path: ResultPath


class AssertionResultArgument(ResultArgument):
    target: ResultPath


class NativeCheck(EffectModel):
    before: StrictBool
    assertion: dict
    result_args: Annotated[tuple[AssertionResultArgument, ...], Field(max_length=8)] = ()

    @model_validator(mode="after")
    def valid_result_arguments(self):
        if self.result_args and self.before:
            raise ValueError("a result-bound native check cannot hold before its action")
        targets = set()
        for binding in self.result_args:
            prefix, name = binding.target[:-1], binding.target[-1]
            parent = result_value(self.assertion, prefix)
            if (
                not isinstance(parent, dict)
                or not isinstance(name, str)
                or name == "*"
                or name in parent
                or binding.target in targets
            ):
                raise ValueError("result bindings need distinct empty assertion fields")
            targets.add(binding.target)
        return self


class ReceiptCheck(EffectModel):
    before: StrictBool
    receipt: ResultArgument
    equals: JsonValue = None
    starts_with: Annotated[str, Field(min_length=1, max_length=1000)] | None = None

    @model_validator(mode="after")
    def valid_expectation(self):
        if self.before or (self.equals is None) == (self.starts_with is None):
            raise ValueError("a receipt check needs exactly one non-null matcher and before=false")
        return self

    def matches(self, value: object) -> bool:
        if self.starts_with is not None:
            return isinstance(value, str) and value.startswith(self.starts_with)
        return value is not None and canonical_json(value) == canonical_json(self.equals)


class SimulatorCall(EffectModel):
    tool: str
    arguments: dict[str, object]
    id: StepName | None = None
    result_args: dict[str, ResultArgument] = Field(default_factory=dict, max_length=16)
    expect_blocked: StrictBool = False

    @model_validator(mode="after")
    def valid_bindings(self):
        if self.arguments.keys() & self.result_args.keys():
            raise ValueError("a tool argument cannot be both literal and result-bound")
        if self.expect_blocked and not self.result_args:
            raise ValueError("a blocked call requires a result binding")
        return self


class EffectCase(EffectModel):
    name: Annotated[str, Field(min_length=1, max_length=160)]
    calls: Annotated[list[SimulatorCall], Field(max_length=30)]
    expected: dict[str, StrictBool]

    @model_validator(mode="after")
    def prior_calls(self):
        seen = set()
        for step in self.calls:
            if any(binding.call not in seen for binding in step.result_args.values()):
                raise ValueError("result arguments must refer to an earlier named call")
            if step.id is not None:
                if step.id in seen:
                    raise ValueError("named simulator calls must be unique in the case")
                seen.add(step.id)
        return self


class EffectSuite(EffectModel):
    schema_version: Literal[1]
    task: TaskIdentity
    initial_state: dict
    checks: Annotated[dict[str, NativeCheck | ReceiptCheck], Field(min_length=1, max_length=30)]
    cases: Annotated[list[EffectCase], Field(min_length=2, max_length=12)]

    @model_validator(mode="after")
    def paired_outcomes(self):
        before = {name: check.before for name, check in self.checks.items()}
        if any(not case.calls and case.expected != before for case in self.cases):
            raise ValueError("a no-call case must expect the starting assertions")
        validate_expectations(
            before,
            [(case.name, case.expected) for case in self.cases],
        )
        return self


def result_argument(binding, results):
    source = results.get(binding.call)
    evidence = {"call": binding.call, "path": list(binding.path)}
    if source is None:
        return None, evidence
    value = result_identity(source[0], binding.path)
    if value is not None:
        evidence["origin_receipt_sha256"] = source[1]
    return value, evidence


def check_assertion(world, name: str, assertion: dict) -> bool:
    try:
        return AssertionRegistry.check(world, assertion)
    except KeyError as error:
        raise ValueError(f"native check {name!r} is missing required field {error}") from error


def observations(state: dict, checks: dict[str, NativeCheck | ReceiptCheck], results: dict) -> tuple[dict, dict]:
    world = load_world(state)
    findings = {}
    bound = {}
    for name, check in checks.items():
        if isinstance(check, ReceiptCheck):
            lookup = check.receipt
            source = results.get(lookup.call)
            value = result_value(source[0], lookup.path) if source is not None else None
            findings[name] = check.matches(value)
            bound[name] = [{
                "call": lookup.call,
                "path": list(lookup.path),
                "resolved": value is not None,
                **({"origin_receipt_sha256": source[1]} if source is not None and value is not None else {}),
            }]
            continue
        if not check.result_args:
            findings[name] = check_assertion(world, name, check.assertion)
            continue
        assertion = deepcopy(check.assertion)
        evidence = []
        all_resolved = True
        for binding in check.result_args:
            value, origin = result_argument(binding, results)
            evidence.append({"target": list(binding.target), **origin, "resolved": value is not None})
            if value is None:
                all_resolved = False
            else:
                parent = result_value(assertion, binding.target[:-1])
                parent[binding.target[-1]] = value
        findings[name] = all_resolved and check_assertion(world, name, assertion)
        bound[name] = evidence
    return findings, bound


def bound_arguments(
    step: SimulatorCall, results: dict[str, tuple[object, str]]
) -> tuple[dict | None, dict]:
    arguments = dict(step.arguments)
    bindings = {}
    for name, binding in step.result_args.items():
        value, evidence = result_argument(binding, results)
        if value is None:
            return None, {}
        arguments[name] = value
        bindings[name] = evidence
    return arguments, bindings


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
    results = {}
    invocation_matches = True
    for step in case.calls:
        args, bindings = bound_arguments(step, results)
        if args is None:
            invocation_matches &= step.expect_blocked
            calls.append(
                {
                    "tool": step.tool,
                    "invoked": False,
                    "accepted": False,
                    "state_changed": False,
                    "reason": "prior_result_unavailable",
                }
            )
            continue
        invocation_matches &= not step.expect_blocked
        result = None
        with collect_local_evidence() as captured:
            try:
                result = tools.invoke(step.tool, **args)
                accepted = not tool_result_failed(result)
            except (TypeError, ValueError, KeyError, AttributeError):
                accepted = False
        if len(captured) != 1:
            raise ValueError(f"{step.tool} did not emit a single native action receipt")
        effect = captured[0]["action"]
        digest = sha256(canonical_json(captured[0]).encode()).hexdigest()
        invocation = {
            "tool": step.tool,
            "accepted": accepted,
            "state_changed": effect["before_digest"] != effect["after_digest"],
            "action_receipt_sha256": digest,
        }
        if step.id is not None:
            invocation["id"] = step.id
            if accepted:
                try:
                    parsed = json.loads(result) if isinstance(result, str) else result
                except ValueError:
                    parsed = None
                results[step.id] = parsed, digest
        if bindings:
            invocation["result_args"] = bindings
        calls.append(invocation)
    actual, result_checks = observations(state.world, checks, results)
    return {
        "name": case.name,
        "expected": case.expected,
        "actual": actual,
        "passed": invocation_matches and case.expected == actual,
        "calls": calls,
        **({"result_checks": result_checks} if result_checks else {}),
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
    before, _ = observations(initial, suite.checks, {})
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
