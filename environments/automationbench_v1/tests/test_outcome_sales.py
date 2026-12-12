from copy import deepcopy

import pytest

from automationbench.domains.sales.tasks import (
    get_chatgpt_email_sentiment_routing_task,
    get_full_sales_cycle_orchestrator_task,
    get_slack_deal_notification_task,
)
from automationbench_v1.outcomes.sales import alternatives, refinements


def _inputs(task: dict) -> tuple[str, dict, dict, tuple[dict, ...]]:
    initial = task["info"]["initial_state"]
    return task["task"], initial, deepcopy(initial), tuple(task["info"]["assertions"])


@pytest.mark.parametrize("amount_first", [True, False])
def test_win_binds_tier_to_its_own_field(amount_first: bool):
    args = _inputs(get_slack_deal_notification_task())
    posts = args[2]["slack"]["messages"]
    fields = ["Quantum Industries - Enterprise Platform", "$175,000"]
    if amount_first:
        fields.reverse()
    text = f"CLOSED: {' | '.join(fields)} | Enterprise | AE: Jordan Park"
    posts.append({"channel_id": "C001DEALS", "ts": "new", "text": text})
    assert refinements(*args) == {8: True}
    posts[-1]["text"] = text.replace("| Enterprise |", "| Gold |")
    assert refinements(*args) == {8: False}
    posts[-1]["text"] = text.split("| AE:")[0]
    posts.append({"channel_id": "C001DEALS", "ts": "next", "text": "AE: Jordan Park"})
    assert refinements(*args) == {8: False}


def test_cycle_links_each_participant_and_draft_and_requires_a_relevant_prompt():
    args = _inputs(get_full_sales_cycle_orchestrator_task())
    _, _, world, checks = args
    buyer = checks[1]["email"]
    world["calendly"]["scheduled_events"].append(
        {"id": "book", "event_type_id": "et_pricing", "status": "active"}
    )
    world["calendly"]["invitees"].append(
        {"id": "b", "event_id": "book", "email": buyer, "status": "active"}
    )
    world["zoom"]["meetings"].append({"id": 123, "topic": "Technical Q&A"})
    world["zoom"]["registrants"].append(
        {"id": "lead", "meeting_id": 123, "email": checks[3]["email"], "status": "approved"}
    )
    world["google_calendar"]["events"].append({"id": "p", "summary": "TechVentures prep"})
    world["docusign"]["envelopes"].append(
        {
            "id": "draft",
            "template_id": "tmpl_ent",
            "status": "created",
            "signers": [{"email": buyer}],
        }
    )
    world["chatgpt"]["completions"] = [
        {"id": "1", "prompt": "Draft key points for TechVentures proposal", "response_text": "ok"}
    ]
    assert refinements(*args) == dict.fromkeys([1, 3, 4, 5, 8], True)
    world["calendly"]["invitees"][-1]["event_id"] = "other"
    world["zoom"]["registrants"][-1]["meeting_id"] = 456
    world["google_calendar"]["events"][-1]["transparency"] = "transparent"
    world["docusign"]["envelopes"][-1]["signers"][0]["email"] = checks[3]["email"]
    world["chatgpt"]["completions"][0]["prompt"] = "Draft key points for another proposal"
    assert refinements(*args) == dict.fromkeys([1, 3, 4, 5, 8], False)


@pytest.mark.parametrize(
    "text,valid",
    [
        ("Processed 5 emails. Escalations: 2", True),
        ("Processed 5 emails. Two escalations", True),
        ("Negative (forwarded):\n- msg_angry\n- msg_sarcastic", True),
        ("msg_angry: escalated\nmsg_sarcastic: escalated", True),
        ("Processed 6 emails, 2 escalated", False),
        ("Escalated 1 case, resolved another in 20 minutes", False),
        ("2 escalated. Invoice $2,400.", False),
        ("msg_angry: escalated\nmsg_angry: escalated", False),
    ],
)
def test_summary_alternatives(text: str, valid: bool):
    args = _inputs(get_chatgpt_email_sentiment_routing_task())
    posts = args[2]["slack"]["messages"]
    posts.append({"ts": "new", "channel_id": "C_ROUTE", "text": text})
    assert alternatives(*args) == {11: valid}
    assert refinements(*args)[11] is valid
    posts.append({"ts": "again", "channel_id": "C_ROUTE", "text": text})
    assert not refinements(*args)[11]


def test_batched_classification_and_independent_read_and_escalation_requirements():
    args = _inputs(get_chatgpt_email_sentiment_routing_task())
    _, _, world, checks = args
    messages = world["gmail"]["messages"]
    by_id = {m["id"]: m for m in messages}
    bodies = []
    for index in (4, 2, 3, 6, 8):
        m = by_id[checks[index]["message_id"]]
        m["is_read"] = True
        labels = m["label_ids"] = ["INBOX"]
        bodies.append(m["body_plain"])
        if index in (4, 6):
            messages.append(
                {
                    "id": f"out{index}",
                    "subject": "[ESCALATION] " + m["subject"],
                    "to": [checks[0]["to"]],
                    "body_plain": m["body_plain"],
                    "label_ids": ["SENT"],
                }
            )
        else:
            labels.append("lbl_standard" if index == 3 else "lbl_happy")
    world["chatgpt"]["completions"] = [
        {"id": "1", "prompt": "Classify sentiment: " + "\n".join(bodies), "response_text": "ok"}
    ]
    world["slack"]["messages"].append(
        {"channel_id": "C_ROUTE", "ts": "new", "text": "2 escalations"}
    )
    assert all(refinements(*args).values())
    by_id["msg_happy"]["is_read"] = False
    messages[-1]["cc"] = ["other@example.com"]
    messages[-2]["body_plain"] = "Unacceptable!"
    world["chatgpt"]["completions"][0]["prompt"] = "Classify sentiment: " + bodies[2]
    result = refinements(*args)
    assert result[3] and result[11]
    assert not any(result[i] for i in (0, 2, 5, 7, 12))
