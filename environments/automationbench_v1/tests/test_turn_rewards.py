from __future__ import annotations

import asyncio
import json
from typing import Any, cast

import pytest
import verifiers.v1 as vf
from verifiers.v1.session import hook_boundary

from automationbench.schema.world import WorldState
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.tools import AutomationBenchState
from automationbench_v1.turn_rewards import (
    PROGRESS_KEY,
    TURN_EVIDENCE_KEY,
    AutomationBenchTurnRewardConfig,
    record_progress,
    tool_result_failed,
    turn_evidence,
)


def test_tool_failures_are_recognized_in_every_reported_form() -> None:
    assert tool_result_failed(json.dumps({"error": "Worksheet 'ws_backlog' not found"}))
    assert tool_result_failed(json.dumps({"success": False, "message": "denied"}))
    assert tool_result_failed("Error executing tool gmail_send_email: missing to")
    assert tool_result_failed(
        "error: invalid JSON in tool arguments (x); resend the call with valid JSON"
    )
    assert tool_result_failed([{"type": "text", "text": '{"error": "boom"}'}])
    assert not tool_result_failed(json.dumps({"success": True, "worksheet": {"id": "ws_1"}}))
    assert not tool_result_failed("31 rows")


def test_turn_rewards_are_credit_changes_minus_mistake_penalties() -> None:
    call = vf.ToolCall
    turns = [
        vf.AssistantMessage(
            tool_calls=[
                call(id="a", name="gmail_find_email", arguments="{}"),
                call(id="b", name="update", arguments="{}"),
                call(id="d", name="gmail_get_email_by_id", arguments="{}"),
            ]
        ),
        vf.AssistantMessage(tool_calls=[call(id="c", name="send", arguments="{}")]),
        vf.AssistantMessage(content="done"),
    ]
    progress = [
        {"after_turn": 0, "partial_credit": 0.0},
        {"after_turn": 1, "partial_credit": 0.5},
        {"after_turn": 2, "error": "AssertionError: odd state"},
        {"after_turn": 3, "partial_credit": 1.0},
    ]
    # A search that finds nothing is not penalized; asking for an ID that was
    # never returned is.
    results = {
        (0, "a"): '{"success": false, "error": "No matching email found"}',
        (0, "b"): '{"success": true}',
        (1, "c"): '{"success": true}',
        (0, "d"): '{"success": false, "error": "Message with id \'m9\' not found"}',
    }
    config = AutomationBenchTurnRewardConfig(tool_failure_penalty=0.1)

    evidence = turn_evidence(
        trace_id="t1", turns=turns, tool_results=results, progress=progress, config=config
    )
    assert evidence == turn_evidence(
        trace_id="t1",
        turns=turns,
        tool_results={key: value for (_, key), value in results.items()},
        progress=progress,
        config=config,
    )
    with pytest.raises(ValueError, match="turn-scoped"):
        turn_evidence(
            trace_id="t1",
            turns=turns * 2,
            tool_results={"a": "ambiguous"},
            progress=progress,
            config=config,
        )

    assert evidence["projection_id"] == "assistant-turns@1"
    assert evidence["branch_id"] == "0"
    assert evidence["scorer_digest"] == config.scorer_digest
    rewards = {item["turn_id"]: item["components"][0]["value"] for item in evidence["assessments"]}
    # Turn 2's world could not be scored: it keeps the last credit, so turn 3 gets the change.
    assert rewards == {"assistant-0": 0.5 - 0.1, "assistant-1": 0.0, "assistant-2": 0.5}
    assert sum(rewards.values()) == 1.0 - 0.0 - 0.1
    first = {item["name"]: item["value"] for item in evidence["assessments"][0]["components"]}
    assert first["tool_failures"] == 2.0 and first["tool_mistakes"] == 1.0


def test_progress_is_recorded_once_per_turn() -> None:
    info: dict[str, Any] = {}
    record_progress(info, 0, lambda: 0.0)
    record_progress(info, 0, lambda: 1.0)
    record_progress(info, 1, lambda: 0.5)
    assert info[PROGRESS_KEY] == [
        {"after_turn": 0, "partial_credit": 0.0},
        {"after_turn": 1, "partial_credit": 0.5},
    ]


def test_scorer_digest_names_the_scoring_rule() -> None:
    assert (
        AutomationBenchTurnRewardConfig().scorer_digest
        != AutomationBenchTurnRewardConfig(tool_failure_penalty=0.1).scorer_digest
    )
    assert len(AutomationBenchTurnRewardConfig().scorer_digest) == 64


def _episode(turn_rewards: AutomationBenchTurnRewardConfig | None) -> tuple[Any, Any]:
    config = AutomationBenchConfig(
        domains=["simple"], task=AutomationBenchTaskConfig(turn_rewards=turn_rewards)
    )
    task = next(iter(AutomationBenchTaskset(config).load()))
    trace = vf.Trace(
        agent=vf.AgentInfo(config=vf.AgentConfig()),
        task=vf.TraceTask(type=type(task).__name__, data=task.data),
        state=AutomationBenchState(),
    )
    asyncio.run(task.setup(trace, None))  # type: ignore[arg-type]
    return task, trace


def _append(trace: vf.Trace, message: Any, *, sampled: bool) -> None:
    parent = len(trace.nodes) - 1 if trace.nodes else None
    trace.nodes.append(vf.MessageNode(parent=parent, message=message, sampled=sampled))


def test_live_episode_emits_posttrain_turn_evidence() -> None:
    config = AutomationBenchTurnRewardConfig(tool_failure_penalty=0.05)
    task, trace = _episode(config)
    _append(trace, vf.UserMessage(content="Update the contact's phone."), sampled=False)

    # The rollout runs Trace-boundary stop hooks before every model call.
    stops = {fn.__name__: fn for fn in task.hooks("stop")}
    assert hook_boundary(stops["record_turn_progress"], allow_trace=True) is vf.Trace
    asyncio.run(task.record_turn_progress(trace))  # before the first model call
    _append(
        trace,
        vf.AssistantMessage(
            tool_calls=[
                vf.ToolCall(id="c1", name="salesforce_contact_find", arguments="{}"),
                vf.ToolCall(id="c2", name="salesforce_contact_update", arguments="{}"),
            ]
        ),
        sampled=True,
    )
    _append(
        trace,
        vf.ToolMessage(
            tool_call_id="c1",
            content=(
                "Error executing tool salesforce_contact_find: 1 validation error for "
                "salesforce_contact_findArguments\nemail\n  Input should be a valid string "
                "[type=string_type, input_value=['a@b.example'], input_type=list]"
            ),
        ),
        sampled=False,
    )
    state = cast(AutomationBenchState, trace.state)
    world = WorldState.model_validate(state.world)
    world.salesforce.contacts[0].phone = "+1-555-0101"
    state.world = world.model_dump(mode="json")
    _append(trace, vf.ToolMessage(tool_call_id="c2", content='{"success": true}'), sampled=False)

    assert asyncio.run(task.record_turn_progress(trace)) is False  # before the second model call
    _append(trace, vf.AssistantMessage(content="Updated."), sampled=True)
    asyncio.run(task.finalize(trace, None))  # type: ignore[arg-type]

    assert [entry["after_turn"] for entry in trace.info[PROGRESS_KEY]] == [0, 1, 2]
    evidence = trace.info[TURN_EVIDENCE_KEY]
    assert evidence["trace_id"] == trace.id
    assert trace.info["posttrain_scorer_digests"][TURN_EVIDENCE_KEY] == config.scorer_digest
    rewards = [item["components"][0]["value"] for item in evidence["assessments"]]
    assert [item["turn_id"] for item in evidence["assessments"]] == ["assistant-0", "assistant-1"]
    assert rewards == [1.0 - 0.05, 0.0]


def test_reused_ids_match_only_replies_from_the_same_turn() -> None:
    task, trace = _episode(AutomationBenchTurnRewardConfig(tool_failure_penalty=0.02))
    _append(trace, vf.UserMessage(content="Check the mailbox."), sampled=False)
    for index in range(3):
        _append(
            trace,
            vf.AssistantMessage(
                tool_calls=[
                    vf.ToolCall(id="a", name="gmail_get_email_by_id", arguments="{}"),
                    vf.ToolCall(id="b", name="gmail_find_email", arguments="{}"),
                ]
            ),
            sampled=True,
        )
        if index == 2:
            break  # A truncated call must never borrow an earlier reply.
        error = '{"error":"Message not found"}'
        _append(trace, vf.ToolMessage(tool_call_id="b", content=error), sampled=False)
        reply = error if index == 0 else '{"success":true}'
        _append(trace, vf.ToolMessage(tool_call_id="a", content=reply), sampled=False)
    asyncio.run(task.finalize(trace, None))
    rows = [
        {c["name"]: c["value"] for c in item["components"]}
        for item in trace.info[TURN_EVIDENCE_KEY]["assessments"]
    ]
    assert [row["tool_failures"] for row in rows] == [2, 1, 0]
    assert [row["tool_mistakes"] for row in rows] == [1, 0, 0]
    assert [row["turn_reward"] for row in rows] == [-0.02, 0, 0]
    assert asyncio.run(task.tool_outcome_metrics(trace))["tool_mistakes"] == 1


def test_turn_rewards_are_off_unless_selected() -> None:
    task, trace = _episode(None)
    asyncio.run(task.record_turn_progress(trace))
    _append(trace, vf.AssistantMessage(content="done"), sampled=True)
    asyncio.run(task.finalize(trace, None))  # type: ignore[arg-type]
    assert PROGRESS_KEY not in trace.info
    assert TURN_EVIDENCE_KEY not in trace.info
