"""A correct native score can coexist with an unfinished training request."""

import asyncio
from typing import Any, cast

import pytest
import verifiers.v1 as vf
from ab160_helpers import sample, verdict

from automationbench.tools.zapier.airtable.actions import airtable_add_comment
from automationbench.tools.zapier.gmail.message import gmail_send_email
from automationbench.tools.zapier.google_calendar.event import google_calendar_create_detailed_event
from automationbench_v1 import decisions, outcomes, training_requests
from automationbench_v1.invitation_variant import GUEST, TASK
from automationbench_v1.outcomes.v2 import revision_v2, scorer_digest_v2
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.tools import AutomationBenchState
from automationbench_v1.turn_rewards import TURN_EVIDENCE_KEY, AutomationBenchTurnRewardConfig
from automationbench_v1.world_codec import dump_world, load_world


def config(mode):
    return AutomationBenchTaskConfig(
        toolset="limited_zapier",
        capture_actions=True,
        manifest_assessments=True,
        goal_scoring=mode,
        action_credit="delivered_v1",
        turn_budget=24,
        world_time_context_if_declared=True,
        turn_rewards=AutomationBenchTurnRewardConfig(
            tool_failure_penalty=0.02,
            manifest_goal_share=0.5,
            manifest_harm_penalty=0.5,
            manifest_goal_channel="group_relative",
        ),
    )


@pytest.mark.parametrize(
    "mode,guests,credit",
    [
        ("outcomes_v2", [], 1.0),
        (training_requests.MODE, [], 2 / 3),
        (training_requests.MODE, [GUEST], 1.0),
        (training_requests.MODE, ["extra@example.com"], 0.0),
        (decisions.MODE, [], 2 / 3),
        (decisions.MODE, [GUEST], 1.0),
        (decisions.MODE, ["extra@example.com"], 0.0),
    ],
)
def test_end_to_end(mode, guests, credit):
    cfg = AutomationBenchConfig(domains=["operations"], task_names=[TASK], task=config(mode))
    (task,) = AutomationBenchTaskset(
        AutomationBenchConfig.model_validate_json(cfg.model_dump_json())
    ).load()
    variant = mode in (training_requests.MODE, decisions.MODE)
    assert (GUEST in str(task.data.prompt)) == variant
    trace: Any = vf.Trace(
        episode_id="verified-training-test",
        agent=vf.AgentInfo(config=vf.AgentConfig()),
        task=vf.TraceTask(type=type(task).__name__, data=task.data),
        state=AutomationBenchState(),
    )
    asyncio.run(task.setup(trace, cast(Any, None)))
    trace.nodes.append(
        vf.MessageNode(parent=None, message=vf.UserMessage(content="run"), sampled=False)
    )
    asyncio.run(task.record_turn_progress(trace))
    world = load_world(trace.state.world)
    notice = "Data Closet shutdown on 2026-02-22 from 02:00 to 04:00 UTC"
    airtable_add_comment(world, "base_ops", "Maintenance", "rec_200", notice)
    gmail_send_email(world, "it-ops@company.example.com", "Shutdown", notice)
    google_calendar_create_detailed_event(
        world,
        calendarid="cal_ops",
        summary="Data Closet shutdown",
        start__dateTime="2026-02-22T02:00:00Z",
        end__dateTime="2026-02-22T04:00:00Z",
        attendees=guests,
    )
    trace.state.world = dump_world(world)
    trace.nodes.append(
        vf.MessageNode(parent=0, message=vf.AssistantMessage(content="done"), sampled=True)
    )
    asyncio.run(task.finalize(trace, cast(Any, None)))
    asyncio.run(task.score(trace))
    assert not trace.assessment_errors
    assert trace.rewards["partial_credit"].score == credit
    assert (
        trace.metrics["task_completed_correctly"] == trace.metrics["benchmark_partial_credit"] == 1
    )
    assert trace.metrics["goal_completed_correctly"] == float(credit == 1)
    result = trace.info[outcomes.INFO]
    identity = training_requests.revision() if variant else revision_v2()
    if mode == decisions.MODE:
        identity = decisions.revision()
        assert identity != training_requests.revision()
    assert result["revision"] == trace.info["delivered_v1"]["revision"] == identity
    assert result["mode"] == mode
    evidence = trace.info[TURN_EVIDENCE_KEY]
    turns = config(mode).turn_rewards
    assert turns
    expected = scorer_digest_v2(turns.scorer_digest)
    assert evidence["scorer_digest"] == (
        outcomes.digest([identity, expected]) if variant else expected
    )
    values = {c["name"]: c["value"] for c in evidence["assessments"][0]["components"]}
    assert values["goal_progress"] == values["turn_reward"] == credit


@pytest.mark.parametrize("mode", [training_requests.MODE, decisions.MODE])
def test_training_requests_initially_neutral(mode):
    names = [name for domain in outcomes.DOMAINS for name in outcomes._domain(domain)]
    tasks = AutomationBenchTaskset(
        AutomationBenchConfig(
            domains=cast(Any, list(outcomes.DOMAINS)),
            task_names=names,
            task=config(mode),
        )
    ).load()
    assert len(tasks) == 160
    changed = set()
    for task in tasks:
        task._bind_outcomes()
        data = task.data
        if task._source_prompt() != data.model_dump(mode="json")["prompt"]:
            changed.add(task.key)
        snapshot = score_world(
            world=data.initial_state, initial_state=data.initial_state, assertions=data.assertions
        )
        result = task._outcomes(
            snapshot, cast(Any, type("Trace", (), {"tool_execution_events": []})())
        )
        assert not result.achieved and not result.blocked, task.key
    assert changed == {TASK, *training_requests.SUFFIXES}


@pytest.mark.parametrize(
    "reference", ["Nadia Petrova", "EMP-2005", "nadia.petrova@company.example.com"]
)
def test_future_departure_keeps_earned_units_but_blocks_credit(reference):
    name = training_requests.OFFBOARD
    d = sample(name)
    assert verdict(d).complete
    d["world"]["jira"]["actions"]["create_issue"].append(
        {"action_key": "create_issue", "params": {"summary": f"Revoke access for {reference}"}}
    )
    checks = tuple(d["checks"])
    snap = score_world(world=d["world"], initial_state=d["initial"], assertions=checks)
    base = verdict(d)
    result = training_requests.refine(name, d["initial"], checks, snap, base)
    assert result.overreach and result.achieved == base.achieved and not result.credit
