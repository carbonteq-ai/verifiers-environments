"""Policy provenance on local Gmail reads and optional recorded native traces."""

import json
import os
import subprocess

import pytest
import verifiers.v1 as vf

from automationbench.tools.zapier.gmail.message import gmail_find_email
from automationbench_v1.capture import canonical_json
from automationbench_v1.delivered import delivered_evidence
from automationbench_v1.policy_reads import _bodies, discover
from automationbench_v1.taskset import AutomationBenchData, AutomationBenchState
from automationbench_v1.world_codec import load_world


def _read(query="", format="full"):
    world = load_world(
        {
            "gmail": {
                "messages": [
                    {"id": key, "body_plain": "Full policy " + key, "snippet": "Policy"}
                    for key in ("procedure", "override")
                ]
            }
        }
    )
    args = {"query": query, "format": format}
    call = {"name": "gmail_find_email", "arguments": json.dumps(args)}
    action = {
        "arguments_json": canonical_json(dict(**args, max_results=10, include_spam_trash=False))
    }
    return world, call, action, gmail_find_email(world, query=query, format=format)


@pytest.mark.parametrize("format", ["metadata", "minimal"])
def test_snippets_and_identifiers_do_not_convey_policy(format):
    assert _bodies(*_read(format=format)) == set()


def test_exact_body_and_query_replay():
    assert _bodies(*_read()) == {"procedure", "override"}
    assert _bodies(*_read("missing")) == set()
    world, call, action, raw = _read("procedure")
    for fabricated in (raw.replace("Full policy", "Forged"), _read("override")[3]):
        with pytest.raises(ValueError, match="different Gmail result"):
            _bodies(world, call, action, fabricated)
    with pytest.raises(ValueError, match="different effective arguments"):
        _bodies(world, call, _read("override")[2], raw)


# (step, batch, response), required IDs, first changed world, earliest read.
_CASES = (
    ((1, 1, 230), ("compliance_1",), 21, (18, 1)),
    ((1, 1, 40), ("msg_void_proc", "msg_vp_void_override"), 30, (11, 1)),
    ((1, 2, 30), ("msg_vp_travel",), 13, (10, 1)),
    ((4, 1, 209), ("msg_spon_policy_q1_final",), 10, (4, 0)),
)


@pytest.fixture(scope="module")
def episodes():
    path = os.environ.get("AB160_CURRENT_ZST")
    if not path:
        pytest.skip("set AB160_CURRENT_ZST to compare15/audit/current.zst")
    keys = {f"step/{s}/batch/{b}/response/{r}/attempt/0": (s, b, r) for (s, b, r), *_ in _CASES}
    traces = {}
    with subprocess.Popen(["zstd", "-dcf", path], stdout=subprocess.PIPE) as proc:
        assert proc.stdout is not None
        try:
            for line in proc.stdout:
                if not any(key.encode() in line for key in keys):
                    continue
                [record] = json.loads(line)["traces"]
                key = record["info"]["posttrain_rollout_id"]
                if key in keys:
                    traces[keys[key]] = vf.Trace[
                        AutomationBenchData, AutomationBenchState, vf.AgentConfig
                    ].model_validate(record)
                if len(traces) == len(keys):
                    break
        finally:
            proc.terminate()
    assert len(traces) == len(keys)
    return traces


@pytest.mark.parametrize(("key", "required", "write", "read"), _CASES)
def test_recorded_read(episodes, key, required, write, read):
    trace = episodes[key]
    initial = trace.task.data.initial_state
    assert discover(trace, initial, required, write) == (read,)
    assert discover(trace, initial, required * 2, write) == (read,)
    assert discover(trace, initial, required + ("missing",), write) == ()
    assert discover(trace, initial, required, read[0]) == ()

    def at_read(**kwargs):
        return [
            a["role"]
            for a in delivered_evidence(trace, **kwargs)["actions"]
            if (a["node_index"], a["call_index"]) == read
        ]

    assert at_read(training_variant=True) == []
    assert at_read(decision_credit=True) == ["positive"]


@pytest.mark.parametrize(
    "fault", ["missing", "duplicate", "reordered", "parent", "result", "conflict", "body", "path"]
)
def test_malformed_evidence(episodes, fault):
    key, required, write, read = _CASES[0]
    trace = episodes[key].model_copy(deep=True)
    initial = trace.task.data.initial_state
    events = list(trace.tool_execution_events)
    start = next(
        i
        for i, e in enumerate(events)
        if e.source == "harness"
        and e.phase == "before"
        and (e.node_index, e.emitted_call_index) == read
    )
    idx = start + 3
    if fault == "missing":
        del events[idx]
    elif fault == "duplicate":
        events.insert(idx, events[idx])
    elif fault == "reordered":
        events[idx - 1], events[idx] = events[idx], events[idx - 1]
    elif fault == "body":
        initial["gmail"]["messages"][0]["body_plain"] = "Different policy"
    elif fault == "path":
        nodes = list(trace.nodes)
        nodes[write] = nodes[write].model_copy(update={"parent": read[0]})
        trace = trace.model_copy(update={"nodes": tuple(nodes)})
    else:
        receipt = json.loads(events[idx].receipt_json)
        if fault == "parent":
            receipt["parent_execution_id"] = "other"
        elif fault == "result":
            receipt["result_json"] = json.dumps('{"success":true}')
        else:
            receipt["state_conflict"] = True
        events[idx] = events[idx].model_copy(update={"receipt_json": json.dumps(receipt)})
    altered = trace.model_copy(update={"tool_execution_events": tuple(events)})
    assert discover(altered, initial, required, write) == ()
