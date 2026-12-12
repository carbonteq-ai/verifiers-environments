"""Exercise packaged task outcomes, real tool writes and worker reconstruction."""

import asyncio
import json
from typing import Any, cast

import pytest
import verifiers.v1 as vf

from automationbench_v1 import outcomes
from automationbench_v1.capture import RAW_ACTION_KIND
from automationbench_v1.expansion import OUTPUTS, TASKS, fields
from automationbench_v1.manifest_assessments import ManifestAssessmentTask
from automationbench_v1.outcomes.support import pulled_contacts
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTask,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
    Domain,
)
from automationbench_v1.tools import AutomationBenchState, _registry
from automationbench_v1.turn_rewards import TURN_EVIDENCE_KEY, AutomationBenchTurnRewardConfig
from automationbench_v1.world_codec import dump_world, load_world


@pytest.fixture(scope="module")
def roster():
    names = [k for d in outcomes.DOMAINS for k in outcomes._domain(d)]
    config = AutomationBenchConfig(
        domains=cast(list[Domain], list(outcomes.DOMAINS)),
        task_names=names,
        task=AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            capture_actions=True,
            toolset="limited_zapier",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    return {task.key: task for task in AutomationBenchTaskset(config).load()}


def _score(task, world):
    data = task.data
    snap = score_world(initial_state=data.initial_state, world=world, assertions=data.assertions)
    return outcomes.evaluate(task.key, data.initial_state, data.assertions, snap)


def test_roster_bound_and_no_initial_awards(roster):
    assert len(roster) == 160
    assert sum(len(outcomes.load_manifest(k).effects) for k in roster) == 791
    for name, task in roster.items():
        assert isinstance(task, ManifestAssessmentTask)
        data = task.data
        result = _score(task, data.initial_state)
        assert not result.achieved and not result.broken and not result.overreach, name
        assert result.credit == 0 and not result.complete
        rule = outcomes.load_manifest(name)
        for e in rule.effects:
            assert (
                e.id
                == outcomes.digest([name, e.requires, [data.assertions[i] for i in e.requires]])[
                    :20
                ]
            )


def _write(world, effect):
    kind = effect.split("|")[0]
    args = fields(effect)
    if kind == "mail":
        args = {"to": args["to"][0], "subject": args["subject"], "body": args["body_plain"]}
    if kind == "log":
        args = {
            "spreadsheet_id": "desk",
            "worksheet_id": "journal",
            "cells": {"Case": args["cells.Case"], "Action": args["cells.Action"]},
        }
    if kind == "post":
        args["channel"] = args.pop("channel_id")
    args = {key.removeprefix("params."): value for key, value in args.items()}
    _registry().execute(OUTPUTS[kind][0], json.dumps(args), world=world)


@pytest.mark.parametrize("name", TASKS)
def test_real_writes_near_miss_complete_overreach(roster, name):
    task = roster[name]
    case = TASKS[name]
    world = load_world(task.data.initial_state)
    for effect in case.effects[:-1]:
        _write(world, effect)
    near = _score(task, dump_world(world))
    assert not near.complete and near.credit < 1
    _write(world, case.effects[-1])
    done = _score(task, dump_world(world))
    assert done.complete and done.credit == 1
    _write(world, case.prohibited)
    extra = _score(task, dump_world(world))
    assert extra.broken and not extra.complete and extra.credit == 0


def test_closed_binding_and_default_compatibility(roster):
    with pytest.raises(ValueError, match="contact reads"):
        AutomationBenchTaskset(
            AutomationBenchConfig(
                domains=["support"],
                task_names=["support.intercom_winback"],
                task=AutomationBenchTaskConfig(goal_scoring="hybrid_v1"),
            )
        ).load()
    assert "goal_scoring" not in AutomationBenchTaskConfig().model_dump(mode="json")
    task = roster["finance.net_rebate_lots"]
    data = task.data
    prompt = data.model_dump(mode="json")["prompt"]
    with pytest.raises(ValueError, match="task changed"):
        outcomes.bind(task.key, tuple(reversed(data.assertions)), prompt, data.initial_state)
    with pytest.raises(ValueError, match="source changed"):
        outcomes.bind(task.key, data.assertions, prompt, {})
    prompt[-1]["content"] += " Something else"
    with pytest.raises(ValueError, match="task changed"):
        outcomes.bind(task.key, data.assertions, prompt, data.initial_state)
    with pytest.raises(ValueError, match="no reviewed"):
        outcomes.load_manifest("finance.unknown")
    with pytest.raises(ValueError, match="separate"):
        AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            turn_rewards=AutomationBenchTurnRewardConfig(
                manifest_goal_share=0.5, manifest_harm_penalty=0.5
            ),
        )


@pytest.mark.parametrize("mode", ["hybrid_v1", "outcomes_v1"])
def test_worker_hooks(roster, mode):
    template = roster["finance.net_rebate_lots"]
    rewards = AutomationBenchTurnRewardConfig(
        tool_failure_penalty=0.02,
        manifest_goal_share=0.5,
        manifest_harm_penalty=0.5,
        manifest_goal_channel="group_relative",
    )
    config = AutomationBenchTaskConfig(
        goal_scoring=mode, turn_rewards=rewards, manifest_assessments=True
    )
    task: Any = AutomationBenchTask(
        template.data, AutomationBenchTaskConfig.model_validate_json(config.model_dump_json())
    )
    assert isinstance(task, ManifestAssessmentTask)
    trace: vf.Trace = vf.Trace(
        agent=vf.AgentInfo(config=vf.AgentConfig()),
        task=vf.TraceTask(type=type(task).__name__, data=task.data),
        state=AutomationBenchState(),
    )
    asyncio.run(task.setup(trace, cast(Any, None)))
    trace.nodes.append(
        vf.MessageNode(parent=None, message=vf.UserMessage(content="run"), sampled=False)
    )
    asyncio.run(task.record_turn_progress(trace))
    state = cast(AutomationBenchState, trace.state)
    world = load_world(state.world)
    _write(world, TASKS[task.key].effects[0])
    state.world = dump_world(world)
    trace.nodes.append(
        vf.MessageNode(parent=0, message=vf.AssistantMessage(content="done"), sampled=True)
    )
    asyncio.run(task.finalize(trace, cast(Any, None)))
    asyncio.run(task.score(trace))
    assert trace.metrics["goal_partial_credit"] == 0.5
    scalar = trace.rewards["partial_credit"]
    assert scalar is not None and scalar.score == 0.5
    assert asyncio.run(task.partial_credit(trace)) == 0.5
    metrics = asyncio.run(task.outcome_metrics(trace))
    assert metrics["goal_completed_correctly"] == metrics["task_completed_correctly"] == 0
    assert trace.info[outcomes.INFO]["goals_achieved"] == 1
    evidence = trace.info[TURN_EVIDENCE_KEY]
    assert evidence["scorer_digest"] == outcomes.scorer_digest(mode, rewards.scorer_digest)
    assert trace.info["posttrain_scorer_digests"][TURN_EVIDENCE_KEY] == evidence["scorer_digest"]
    components = {c["name"]: c["value"] for c in evidence["assessments"][0]["components"]}
    assert components["goal_progress" if mode == "outcomes_v1" else "assertion_progress"] == 0.5
    assert components["turn_reward"] == 0.5
    assert "manifest_harms" in components
    assert sum(v for k, v in components.items() if k.startswith("outcome_goal/")) == 0.5


def test_split_evidence_is_not_a_completed_delivery(roster):
    task = roster["sales.historical_context_pipeline_report"]
    world = load_world(task.data.initial_state)
    address = task.data.assertions[0]["to"]
    body = " ".join(task.data.assertions[0]["body_contains"])
    _write(world, f"mail|{address}|Weekly Pipeline Update|{body}")
    _write(world, f"mail|{address}|Feb 26|$522,000")
    split = _score(task, dump_world(world))
    assert len(split.split) == 1 and split.credit == 0
    _write(world, f"mail|{address}|Weekly Pipeline Update Feb 26|{body}")
    joined = _score(task, dump_world(world))
    assert joined.achieved == split.split and 0 < joined.credit < 1


def test_read_scope_uses_returned_records_only():
    def receipt(name, status, ids):
        result = {"success": True, "contacts": [{"id": i} for i in ids]}
        action = {
            "tool_name": name,
            "status": status,
            "result_json": json.dumps(json.dumps(result)),
        }
        return {"evidence_json": [json.dumps({"kind": RAW_ACTION_KIND, "action": action})]}

    assert pulled_contacts(
        [
            receipt("intercom_find_contact", "returned", ["first"]),
            receipt("intercom_list_contacts", "returned", ["first", "second"]),
            receipt("intercom_find_contact", "raised", ["third"]),
            receipt("intercom_add_tag_to_contact", "returned", ["fourth"]),
        ]
    ) == {"first", "second"}


def test_no_duplicate_or_undone_witnesses():
    turns = [{"components": []} for _ in range(4)]
    evidence = {"scorer_digest": "base", "assessments": turns}
    progress = [
        {"after_turn": i, "achieved": v} for i, v in enumerate([[], ["a", "b"], ["a"], [], ["a"]])
    ]
    with pytest.raises(ValueError, match="alignment"):
        outcomes.attach(evidence, "hybrid_v1", progress[1:], 2)
    outcomes.attach(evidence, "hybrid_v1", progress, 2)
    assert all(not t["components"] for t in turns[:-1])
    assert turns[-1]["components"] == [{"name": "outcome_goal/a", "value": 0.5, "status": "valid"}]
