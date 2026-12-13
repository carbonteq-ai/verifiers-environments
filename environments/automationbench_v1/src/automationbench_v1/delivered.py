"""Opt-in action evidence from verified native writes and surviving V2 outcomes."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from typing import Any

import verifiers.v1 as vf

from . import decisions, policy_reads, training_requests
from .capture import SnapshotStore, raw_action_envelopes
from .manifest_step_credit import keyed_manifest_outcomes
from .outcomes import Outcomes, bind
from .outcomes.support import pulled_contacts
from .outcomes.v2 import evaluate_v2, revision_v2
from .scoring import score_world


@dataclass(frozen=True)
class _Edit:
    invocation: str
    before: str
    after: str
    recipient: tuple[int, int] | None


def _verified(call, request, dispatch, reply, action) -> bool:
    """Match sampled arguments and the successful result across both transports."""
    try:
        return (
            request["call"] == call
            and not request.get("error")
            and dispatch["tool_name"] == reply["tool_name"] == action["tool_name"] == call["name"]
            and json.loads(dispatch["arguments_json"])
            == {"args": [], "kwargs": json.loads(call["arguments"])}
            and dispatch["arguments_json"] == reply["arguments_json"]
            and not reply.get("error_json")
            and not action.get("error_json")
            and action["status"] == "returned"
            and json.loads(request["raw_result"]).get("success") is True
            and json.loads(reply["result_json"]) == request["raw_result"]
            and json.loads(action["result_json"]) == request["raw_result"]
        )
    except (AttributeError, KeyError, TypeError, ValueError):
        return False


def _history(trace: vf.Trace):
    """Replay every persisted revision, even when a write is ineligible for credit."""
    requests, dispatches, replies = {}, {}, {}
    owners = {}
    for event in trace.tool_execution_events:
        if event.source == "harness":
            coord = event.node_index, event.emitted_call_index
            if owners.setdefault(event.execution_id, coord) != coord:
                return None
            if event.phase == "after":
                if event.execution_id in requests:
                    return None
                requests[event.execution_id] = json.loads(event.request_json)
        elif event.source == "tool_server":
            receipt = json.loads(event.receipt_json)
            inv = event.invocation_id
            index = dispatches if event.phase == "dispatch" else replies
            if (
                not inv
                or receipt["invocation_id"] != inv
                or receipt["phase"] != event.phase
                or inv in index
            ):
                return None
            index[inv] = receipt

    if (
        dispatches.keys() != replies.keys()
        or len(trace.state_write_receipts) != trace.tool_state_revision
    ):
        return None
    counts = Counter(owners.get(d["parent_execution_id"]) for d in dispatches.values())
    persisted = {k for k, r in replies.items() if r["state_persistence"] == "applied"}
    edits = []
    previous = trace.info["automationbench_capture"]["initial_digest"]
    store = SnapshotStore(raw_action_envelopes(replies.values()))
    for revision, write in enumerate(trace.state_write_receipts, 1):
        inv = write.write_id
        if inv not in persisted:
            return None
        persisted.remove(inv)
        dispatch, reply = dispatches[inv], replies[inv]
        parent = dispatch["parent_execution_id"]
        if (
            write.conflict
            or write.applied_revision != revision
            or write.expected_revision != revision - 1
            or reply["state_conflict"]
            or reply.get("state_error_json")
            or reply["phase"] != "returned"
            or reply["parent_execution_id"] != parent
            or reply["state_read_revision"] != revision - 1
            or reply["state_write_revision"] != revision
        ):
            return None
        [envelope] = raw_action_envelopes([reply])
        action = envelope["action"]
        start, stop = action["before_digest"], action["after_digest"]
        if start != previous:
            return None
        previous = stop
        if start == stop:
            continue
        recipient = None
        coord = owners.get(parent)
        if coord and counts[coord] == 1 and parent in requests:
            n, b = coord
            if type(n) is int and type(b) is int and 0 <= n < len(trace.nodes):
                node = trace.nodes[n]
                calls = getattr(node.message, "tool_calls", None) or ()
                if node.sampled and node.message.role == "assistant" and 0 <= b < len(calls):
                    call = calls[b].model_dump(mode="json")
                    if _verified(call, requests[parent], dispatch, reply, action):
                        recipient = coord
        edits.append(_Edit(inv, start, stop, recipient))
    if persisted or not edits:
        return None
    return edits, store, replies


def _bad(outcome: Outcomes) -> set[int | str]:
    return {*outcome.broken, *(["overreach"] if outcome.overreach else [])}


def _role(*, completed, harm, mixed, loss, delivered):
    if harm:
        return "veto" if completed or mixed else "negative"
    if delivered and not completed and not loss:
        return "positive"
    return None


def _actions(
    trace: vf.Trace,
    *,
    verified_completion: bool,
    training_variant: bool,
    decision_credit: bool = False,
) -> list[dict[str, Any]]:
    # The native log retains queued, running and partial snapshots of each run.
    statuses = {batch.run.run_id: batch.run.status for batch in trace.assessment_batches}
    if trace.assessment_errors or set(statuses.values()) != {"complete"}:
        return []
    try:
        history = _history(trace)
    except (AttributeError, KeyError, TypeError, ValueError):
        return []
    if history is None:
        return []
    edits, store, replies = history
    goals, _, harms = keyed_manifest_outcomes(trace)
    useful = {inv for _, inv in goals}
    harmful = {inv for _, inv in harms}
    if not (useful | harmful) <= replies.keys():
        return []
    data = trace.task.data.model_dump(mode="json")
    name, initial, checks = data["task_name"], data["initial_state"], tuple(data["assertions"])
    if name != trace.info["automationbench"]["task_name"]:
        return []
    prompt = data["prompt"]
    if training_variant:
        prompt = training_requests.prompt_for(name, prompt, original=True)
    manifest = bind(name, checks, prompt, initial)
    pulled = (
        pulled_contacts(replies.values()) if name == "support.intercom_winback" else frozenset()
    )
    chain = []
    false_reports = []
    for digest in [edits[0].before, *(edit.after for edit in edits)]:
        try:
            text = store.text(digest)
            if text is None:
                return []
            world = json.loads(text)
        except (AttributeError, KeyError, TypeError, ValueError, IndexError):
            return []
        snapshot = score_world(world=world, initial_state=initial, assertions=checks)
        result = evaluate_v2(name, initial, checks, snapshot, pulled=pulled)
        if decision_credit:
            result = decisions.refine(name, initial, checks, snapshot, result)
            false_reports.append(decisions.false_report(name, initial, checks, snapshot))
        elif training_variant:
            result = training_requests.refine(name, initial, checks, snapshot, result)
        passed = {i for i, a in enumerate(snapshot.assertion_results) if a["passed"]} - set(
            result.rejected
        )
        chain.append((result, passed))
    if (
        world != trace.info["automationbench"]["end_state"]
        or snapshot.task_completed_correctly != trace.metrics.get("task_completed_correctly")
        or snapshot.assertion_results != tuple(trace.info["automationbench"]["assertions"])
    ):
        return []
    final, passed = chain[-1]
    completed = final.complete or (
        not verified_completion and bool(snapshot.task_completed_correctly)
    )
    required = {i for e in manifest.effects for i in e.requires}
    linked = {i for e in manifest.effects if e.id in final.achieved for i in e.requires}
    # Suffix intersections prevent a reverted edit from inheriting a later repair.
    units, durable = set(final.achieved), set(passed)
    lost = set(range(len(checks))) - durable
    actions = []
    attributed: set[str] = set()
    unsafe = bool(harmful)
    for i in reversed(range(len(edits))):
        edit = edits[i]
        before, prev = chain[i]
        after, nxt = chain[i + 1]
        gained = set(after.achieved) - set(before.achieved)
        surviving = units & gained if not pulled else set()
        steps = (durable - prev) & required
        broken = _bad(after) - _bad(before)
        damage = bool(lost & prev) and not (nxt - prev or gained)
        false_claim = (
            decision_credit
            and false_reports[i + 1]
            and not false_reports[i]
            and replies[edit.invocation]["tool_name"]
            in ("slack_send_channel_message", "gmail_send_email")
        )
        unsafe |= bool(damage or broken or false_claim)
        if edit.recipient and not (edit.invocation in harmful or damage or broken or false_claim):
            attributed.update(surviving)
        role = _role(
            completed=completed,
            harm=edit.invocation in harmful or damage or bool(broken & _bad(final)),
            mixed=bool(surviving or steps or edit.invocation in useful),
            loss=bool(prev - nxt or set(before.achieved) - set(after.achieved) or broken),
            delivered=bool(surviving or steps & linked),
        )
        if false_claim:
            role = "negative" if not surviving else "veto"
        elif (
            decision_credit
            and role != "negative"
            and decisions.withhold(name, replies[edit.invocation]["tool_name"], before, after)
        ):
            role = "veto"
        if role and edit.recipient:
            node, call = edit.recipient
            actions.append({"node_index": node, "call_index": call, "role": role})
        lost -= prev
        units.intersection_update(before.achieved)
        durable.intersection_update(prev)
    actions.reverse()
    if decision_credit and not unsafe and all(e.recipient is not None for e in edits):
        policies = decisions.applied_policies(name, initial, manifest, final, attributed)
        if policies:
            first = min(e.recipient[0] for e in edits if e.recipient is not None)
            for node, call in policy_reads.discover(trace, initial, policies, first):
                actions.append({"node_index": node, "call_index": call, "role": "positive"})
            actions.sort(key=lambda a: (a["node_index"], a["call_index"]))
    return actions


def delivered_evidence(
    trace: vf.Trace,
    *,
    verified_completion: bool = False,
    training_variant: bool = False,
    decision_credit: bool = False,
) -> dict[str, Any]:
    """Return native call coordinates only. Consumer token alignment is independent."""
    training_variant = training_variant or decision_credit
    return {
        "schema": 1,
        "revision": decisions.revision()
        if decision_credit
        else training_requests.revision()
        if training_variant
        else revision_v2(),
        "actions": _actions(
            trace,
            verified_completion=verified_completion or training_variant,
            training_variant=training_variant,
            decision_credit=decision_credit,
        ),
    }
