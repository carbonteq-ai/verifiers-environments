"""Live score integration and optional replay of private native episodes."""

import asyncio
import json
import os
import subprocess
from typing import Any

import pytest
import verifiers.v1 as vf

from automationbench_v1.delivered import _role, delivered_evidence
from automationbench_v1.outcomes.v2 import revision_v2
from automationbench_v1.taskset import (
    AutomationBenchData,
    AutomationBenchTask,
    AutomationBenchTaskConfig,
)
from automationbench_v1.tools import AutomationBenchState


def test_config_preserves_default_fingerprint():
    assert "action_credit" not in AutomationBenchTaskConfig().model_dump()
    with pytest.raises(ValueError, match="requires capture_actions"):
        AutomationBenchTaskConfig(action_credit="delivered_v1")
    config = AutomationBenchTaskConfig(
        action_credit="delivered_v1", capture_actions=True, manifest_assessments=True
    )
    assert config.goal_scoring is None
    assert config.model_dump()["action_credit"] == "delivered_v1"


@pytest.mark.parametrize(
    ("completed", "harm", "mixed", "loss", "delivered", "expected"),
    [
        (False, False, True, False, True, "positive"),
        (False, False, True, True, True, None),
        (False, False, True, False, False, None),
        (False, True, False, True, False, "negative"),
        (False, True, True, False, True, "veto"),
        (True, True, False, True, False, "veto"),
        (True, False, True, False, True, None),
    ],
)
def test_role(completed, harm, mixed, loss, delivered, expected):
    assert (
        _role(completed=completed, harm=harm, mixed=mixed, loss=loss, delivered=delivered)
        == expected
    )


@pytest.fixture(scope="module")
def episodes():
    archive = os.environ.get("AB160_AFTER_ZST")
    if not archive:
        pytest.skip("set AB160_AFTER_ZST to the private resumed native episode archive")
    traces = {}
    with subprocess.Popen(["zstd", "-dcf", archive], stdout=subprocess.PIPE) as process:
        assert process.stdout is not None
        try:
            for line in process.stdout:
                [record] = json.loads(line)["traces"]
                key = record["info"]["posttrain_rollout_id"]
                for i in (5, 14, 34):
                    if key == f"step/1/batch/1/response/{i}/attempt/0":
                        traces[i] = vf.Trace[
                            AutomationBenchData, AutomationBenchState, vf.AgentConfig
                        ].model_validate(record)
                if len(traces) == 3:
                    break
        finally:
            process.terminate()
    assert len(traces) == 3
    return traces


def test_native_score_and_default(episodes):
    for enabled in (False, True):
        trace: Any = episodes[5].model_copy(deep=True)
        trace.state = AutomationBenchState(
            world=trace.info["automationbench"]["end_state"],
            initial_state=trace.task.data.initial_state,
            assertions=trace.task.data.assertions,
        )
        task = AutomationBenchTask(
            trace.task.data,
            AutomationBenchTaskConfig(
                capture_actions=True,
                manifest_assessments=True,
                action_credit="delivered_v1" if enabled else None,
            ),
        )
        before = len(trace.assessment_batches)
        asyncio.run(task.score(trace))
        assert len(trace.assessment_batches) > before and not trace.assessment_errors
        assert trace.metrics["task_completed_correctly"] == 0
        if not enabled:
            assert "delivered_v1" not in trace.info
            continue
        assert trace.info["delivered_v1"] == {
            "schema": 1,
            "revision": revision_v2(),
            "actions": [
                {"node_index": 5, "call_index": i, "role": role}
                for i, role in enumerate(["negative", "positive", "negative", "positive"])
            ],
        }


def test_completed_and_mixed(episodes):
    assert delivered_evidence(episodes[14])["actions"] == []
    assert {"node_index": 16, "call_index": 1, "role": "veto"} in delivered_evidence(episodes[34])[
        "actions"
    ]


def test_conflict_or_changed_terminal_world_abstains(episodes):
    trace = episodes[5].model_copy(deep=True)
    receipt = trace.state_write_receipts[0]
    receipts = (receipt.model_copy(update={"conflict": True}), *trace.state_write_receipts[1:])
    altered = trace.model_copy(update={"state_write_receipts": receipts})
    assert delivered_evidence(altered)["actions"] == []
    trace.info["automationbench"]["end_state"] = {}
    assert delivered_evidence(trace)["actions"] == []


def test_incomplete_assessment_abstains(episodes):
    trace = episodes[5]
    partial = trace.model_copy(update={"assessment_batches": trace.assessment_batches[:-1]})
    assert delivered_evidence(partial)["actions"] == []


def test_mismatched_harness_call_is_ineligible(episodes):
    trace = episodes[5].model_copy(deep=True)
    events = list(trace.tool_execution_events)
    for i, event in enumerate(events):
        if (
            event.source == "harness"
            and event.phase == "after"
            and event.node_index == 5
            and event.emitted_call_index == 1
        ):
            events[i] = event.model_copy(update={"request_json": "{}"})
    trace = trace.model_copy(update={"tool_execution_events": tuple(events)})
    assert [a["call_index"] for a in delivered_evidence(trace)["actions"]] == [0, 2, 3]
