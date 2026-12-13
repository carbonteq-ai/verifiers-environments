"""Attribute complete policy bodies observed before an independently verified edit."""

from __future__ import annotations

import inspect
import json

import verifiers.v1 as vf

from automationbench.tools.zapier.gmail.message import (
    gmail_find_email,
    gmail_get_email_by_id,
    gmail_list_emails,
)
from automationbench.tools.zapier.gmail.thread import gmail_get_thread

from .capture import canonical_json, raw_action_envelopes, trace_snapshot_store
from .world_codec import load_world

_READS = {
    fn.__name__: fn
    for fn in (gmail_find_email, gmail_get_email_by_id, gmail_list_emails, gmail_get_thread)
}


def _bodies(world, call, action, result):
    """Replay only pure local reads. Even matching copies of a forged response fail."""
    read = _READS[call["name"]]
    args = inspect.signature(read).bind(world, **json.loads(call["arguments"]))
    args.apply_defaults()
    captured = {k: v for k, v in args.arguments.items() if k != "world" and v is not None}
    if canonical_json(captured) != action["arguments_json"]:
        raise ValueError("different effective arguments")
    expected = read(*args.args, **args.kwargs)
    if expected != result:
        raise ValueError("different Gmail result")
    data = json.loads(expected)
    if not data.get("success"):
        return set()
    if "message" in data:
        messages = [data["message"]]
    else:
        messages = (data.get("thread") or data).get("messages", [])
    return {m["id"] for m in messages if (m.get("body_plain") or "").strip()}


def _verify(trace, events, call, observed):
    before, dispatch, sent, returned, after = events
    if (
        [e.phase for e in events] != ["before", "dispatch", "dispatch", "returned", "after"]
        or sent.source != "tool_server"
        or returned.source != "tool_server"
    ):
        raise ValueError("incomplete read")
    for index, event in enumerate((before, dispatch, after)):
        request = json.loads(event.request_json)
        decision = json.loads(event.decision_json)
        if (
            event.source != "harness"
            or event.event_index != request["event_index"]
            or event.event_index != index
            or event.execution_id != request["execution_id"]
            or event.execution_id != before.execution_id
            or event.node_index != before.node_index
            or event.emitted_call_index != before.emitted_call_index
            or event.phase != request["phase"]
            or request["call"] != call
            or request["error"]
            or decision["action"] != "allow"
        ):
            raise ValueError("unverified harness")
    ticket = json.loads(dispatch.decision_json)["mcp_dispatch_ticket"]
    args = json.loads(call["arguments"])
    route = json.loads(dispatch.request_json)["mcp_dispatch"]
    if (
        not ticket
        or route["tool_name"] != call["name"]
        or json.loads(route["arguments_json"]) != args
        or observed != request["message"]
        or observed["content"] != request["raw_result"]
        or observed["role"] != "tool"
        or observed["tool_call_id"] != call["id"]
        or observed["name"] != call["name"]
    ):
        raise ValueError("unverified delivery")
    revision = sent.state_revision
    write = trace.state_write_receipts[revision]
    for index, event in enumerate((sent, returned)):
        receipt = json.loads(event.receipt_json)
        if (
            not event.invocation_id
            or event.invocation_id != write.write_id
            or receipt["invocation_id"] != write.write_id
            or event.event_index != index
            or receipt["event_index"] != index
            or receipt["phase"] != event.phase
            or receipt["parent_execution_id"] != before.execution_id
            or receipt["dispatch_ticket"] != ticket
            or receipt["tool_name"] != call["name"]
            or json.loads(receipt["arguments_json"]) != {"args": [], "kwargs": args}
            or receipt["state_read_revision"] != revision
            or event.state_revision != revision + index
            or receipt["error_json"]
            or receipt["state_error_json"]
            or receipt["state_conflict"]
        ):
            raise ValueError("unverified invocation")
    [envelope] = raw_action_envelopes([receipt])
    action = envelope["action"]
    capture = trace.info["automationbench_capture"]
    if (
        revision < 0
        or write.conflict
        or write.expected_revision != revision
        or write.applied_revision != revision + 1
        or receipt["state_persistence"] != "applied"
        or receipt["state_write_revision"] != revision + 1
        or json.loads(receipt["result_json"]) != observed["content"]
        or action != capture["events"][revision]
        or action["occurrence_index"] != revision
        or action["tool_name"] != call["name"]
        or action["status"] != "returned"
        or action["error_json"]
        or action["before_digest"] != capture["initial_digest"]
        or action["after_digest"] != capture["initial_digest"]
        or json.loads(action["result_json"]) != observed["content"]
    ):
        raise ValueError("unverified capture")
    return action


def discover(
    trace: vf.Trace, initial: dict, required: tuple[str, ...], first_write_node: int
) -> tuple[tuple[int, int], ...]:
    """Return the first delivery per required message, once per sampled call.

    The caller verifies the edit chain and policy application. Only serial native
    histories with a linear observation path to that edit are supported.
    """
    if not required or not 0 < first_write_node < len(trace.nodes):
        return ()
    try:
        events = trace.tool_execution_events
        # Setup fills missing thread IDs and timestamps. Reconstruct those from the
        # digest-checked snapshot but authenticate policy content against task data.
        digest = trace.info["automationbench_capture"]["initial_digest"]
        snapshot = trace_snapshot_store(events).text(digest)
        if snapshot is None:
            return ()
        world = load_world(json.loads(snapshot))
        for key in required:
            [source] = [m for m in initial["gmail"]["messages"] if m["id"] == key]
            [actual] = [m for m in world.gmail.messages if m.id == key]
            if (
                actual.from_ != source["from_"]
                or actual.subject != source["subject"]
                or actual.body_plain != source["body_plain"]
            ):
                return ()
        if not trace.nodes[first_write_node].sampled:
            return ()
        starts = {}
        executions = set()
        seen = set()
        active = None
        for i, event in enumerate(events):
            if event.receipt_seq != i:
                return ()
            if event.source == "harness":
                if event.phase == "before":
                    active = event.execution_id
                    coord = event.node_index, event.emitted_call_index
                    if coord in starts or not active or active in executions:
                        return ()
                    starts[coord] = i
                    executions.add(active)
                if active != event.execution_id:
                    return ()
            elif event.source == "tool_server":
                if json.loads(event.receipt_json)["parent_execution_id"] != active:
                    return ()
            else:
                return ()
            identity = event.source, active, event.phase
            if identity in seen:
                return ()
            seen.add(identity)
        if list(starts) != sorted(starts) or (first_write_node, 0) not in starts:
            return ()
        found = {}
        for n, node in enumerate(trace.nodes[: first_write_node + 1]):
            if n and node.parent != n - 1:
                return ()
            if not node.sampled:
                continue
            calls = getattr(node.message, "tool_calls", None) or ()
            if node.message.role != "assistant" or len({c.id for c in calls}) != len(calls):
                return ()
            for b, emitted in enumerate(calls):
                start = starts[n, b]
                if n == first_write_node or emitted.name not in _READS:
                    continue
                if events[start + 1].phase == "rejected":
                    continue
                stop = n + b + 1
                if stop >= first_write_node or trace.nodes[stop].sampled:
                    return ()
                observed = trace.nodes[stop].message.model_dump(mode="json")
                call = emitted.model_dump(mode="json")
                action = _verify(trace, events[start : start + 5], call, observed)
                for key in _bodies(world, call, action, observed["content"]):
                    if key in required:
                        found.setdefault(key, (n, b))
        return tuple(sorted(set(found.values()))) if set(found) == set(required) else ()
    except (
        AttributeError,
        IndexError,
        KeyError,
        TypeError,
        ValueError,
        OverflowError,
        RecursionError,
    ):
        return ()
