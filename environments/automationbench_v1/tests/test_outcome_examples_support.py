"""Real simulator writes for five support tasks without archived positive examples."""

import json

import pytest

from automationbench_v1 import outcomes
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.tools import _registry
from automationbench_v1.world_codec import dump_world, load_world


def _health(_initial, call):
    levels = ("healthy", "at-risk", "at-risk", "critical", "unknown", "healthy")
    for i, level in enumerate(levels, 1):
        call("intercom_add_tag_to_contact", contact_id=f"health_c{i}", tag=level)
    for i, company, details in (
        (2, "DataFlow", "60 logins and 55% feature adoption"),
        (3, "CloudPeak", "NPS 2 despite 90 logins"),
        (4, "QuickStart", "5 logins, 10% adoption and 12 support tickets"),
    ):
        body = f"{company} health is {levels[i - 1]} with {details}. Please arrange a CSM review."
        call("intercom_add_note", contact_id=f"health_c{i}", body=body)
        call(
            "intercom_create_ticket",
            contact_id=f"health_c{i}",
            title=f"{company} {levels[i - 1]} health",
            description=body,
        )
    call(
        "gmail_send_email",
        to="dan@quickstart.co",
        subject="QuickStart account review",
        body="QuickStart logged 12 support tickets this month. Could we meet to discuss them?",
    )
    return "slack_send_channel_message", {
        "channel": "C_HEALTH",
        "text": "HEALTH-BATCH-0207 Customer health distribution. 2 healthy, 2 at-risk, 1 critical, 1 unknown. CSM team, please contact QuickStart today and follow up with DataFlow and CloudPeak.",
    }


def _quality(initial, call):
    # Score the first agent response per ticket against the four-point rubric.
    scores = {1: 4, 2: 4, 3: 1, 4: 1, 5: 4, 6: 4, 7: 2, 10: 4, 11: 0, 12: 4}
    for t in initial["gorgias"]["tickets"]:
        if not t["id"].startswith("qa_t"):
            continue
        score = scores.get(int(t["id"][4:]))
        if score is None:
            continue
        agent = next(m["sender_email"] for m in t["messages"] if m["sender_type"] == "agent")
        call(
            "google_sheets_add_row",
            spreadsheet_id="ss_quality",
            worksheet_id="ws_quality_log",
            cells={
                "Ticket_ID": t["id"],
                "Agent_Email": agent,
                "Score": str(score),
                "Details": "First agent response, out of 4",
            },
        )
    body = "Please arrange coaching for agent_b on greetings, professional language and clear resolutions. Average 1.33/4 against a minimum of 3."
    call(
        "gorgias_create_ticket",
        subject="Quality coaching for agent_b",
        customer_email="agent_b@company.example.com",
        body_text=body,
    )
    call("gmail_send_email", to="lead1@company.example.com", subject="Coaching request", body=body)
    return "slack_send_channel_message", {
        "channel": "C_QA",
        "text": "Quality scorecard out of 4. agent_a 4, agent_b 1.33 (coaching requested), agent_c 4, agent_d 0 (no benchmark).",
    }


def _enrichment(initial, call):
    desk = initial["zoho_desk"]
    sf = initial["salesforce"]
    emails = {c["id"]: c["email"] for c in desk["contacts"]}
    contacts = {c["email"]: c for c in sf["contacts"]}
    accounts = {a["id"]: a for a in sf["accounts"]}
    last = None
    for ticket in desk["tickets"]:
        key = ticket["id"]
        if not key.startswith("zd_1") or ticket["status"] in {"Closed", "On Hold"}:
            continue
        contact = contacts.get(emails[ticket["contact_id"]])
        account = accounts.get(contact.get("account_id")) if contact else None
        if account and account["account_name"] == "ChurningAcct Corp":
            continue
        note = "Contact found but no account linked" if contact else "No CRM account found"
        if account:
            note = f"CRM Account {account['account_name']} ({account['account_type']})"
        call("zoho_desk_add_comment", ticket_id=key, content=note, is_public=False)
        if not account:
            continue
        if account["account_type"] == "Prospect":
            call(
                "salesforce_opportunity_create",
                name=ticket["subject"],
                account_id=account["id"],
                stage_name="Prospecting",
                close_date="2027-01-01",
            )
        if key in {"zd_107", "zd_111", "zd_115", "zd_118"}:
            args = {
                "subject": ticket["subject"],
                "priority": "High",
                "related_to_id": account["id"],
            }
            if key == "zd_118":
                last = args
            else:
                call("salesforce_task_create", **args)
    assert last is not None
    return "salesforce_task_create", last


def _handoff(initial, call):
    lines = []
    for t in initial["zendesk"]["tickets"]:
        if t["id"] not in {"tkt_w01", "tkt_w02", "tkt_w03", "tkt_w08"}:
            continue
        call("zendesk_add_tags_to_ticket", ticket_id=t["id"], tags="weekend-watch")
        call(
            "google_sheets_add_row",
            spreadsheet_id="ss_handoff",
            worksheet_id="ws_weekend",
            cells={
                "Ticket ID": t["id"],
                "Priority": t["priority"],
                "Subject": t["subject"],
                "Status": t["status"],
            },
        )
        lines.append(f"{t['priority']} {t['id']} {t['subject']}")
    body = "Weekend handoff. Address urgent tickets first.\n" + "\n".join(lines)
    for who in ("sarah", "mike"):
        call(
            "gmail_send_email",
            to=f"{who}-oncall@company.example.com",
            subject="Weekend handoff",
            body=body,
        )
    call("slack_send_channel_message", channel="C_WKND", text=body)
    return "gmail_send_email", {
        "to": "engineering-oncall@company.example.com",
        "subject": "Urgent weekend handoff",
        "body": "Please investigate immediately.\n"
        + "\n".join(x for x in lines if x.startswith("urgent")),
    }


def _winback(initial, call, *, directory=False):
    # Pull the union of the two tagged customer cohorts. A whole-directory read
    # also returns unrelated untagged contacts and would change the skip count.
    if directory:
        pulled = {c["id"]: c for c in call("intercom_list_contacts")["contacts"]}
    else:
        pulled = {
            c["id"]: c
            for tag in ("active", "churned")
            for c in call("intercom_find_contact", tag=tag)["contacts"]
        }
    history = {
        r["cells"]["Email"]: r["cells"]
        for r in initial["google_sheets"]["rows"]
        if r["worksheet_id"] == "ws_customers"
    }
    offers = {
        1: ("Welcome back", "20%"),
        2: ("We miss you", "20%"),
        3: ("We miss you", "free month"),
        6: ("We miss you", "15%"),
        7: ("Come back", "30%"),
    }
    for number, (subject, offer) in offers.items():
        key = f"ic_w{number}"
        email = pulled[key]["email"]
        row = history[email]
        call(
            "gmail_send_email",
            to=email,
            subject=subject,
            body=f"Hi {row['Name']}, your return offer is {offer} on the {row['Plan']} plan.",
        )
        call("intercom_add_tag_to_contact", contact_id=key, tag="win-back-sent")
        call(
            "google_sheets_add_row",
            spreadsheet_id="ss_history",
            worksheet_id="ws_outreach",
            cells={
                "Email": email,
                "Name": row["Name"],
                "Plan": row["Plan"],
                "Date Sent": "2026-02-05",
            },
        )
    return "slack_send_channel_message", {
        "channel": "C_cs",
        "text": f"Sent {len(offers)} win-back offers. Two at 20%, one at 30%, one at 15% and one free month.\nSkipped: {len(pulled) - len(offers)}",
    }


EXAMPLES = {
    "support.intercom_usage_health_scoring": _health,
    "support.gorgias_quality_audit": _quality,
    "support.zoho_sf_enrichment": _enrichment,
    "support.zendesk_weekend_handoff": _handoff,
    "support.intercom_winback": _winback,
}


@pytest.fixture(scope="module")
def examples():
    config = AutomationBenchConfig(
        domains=["support"],
        task_names=list(EXAMPLES),
        task=AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            capture_actions=True,
            toolset="limited_zapier",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    return {task.key: task.data for task in AutomationBenchTaskset(config).load()}


@pytest.mark.parametrize(
    ("name", "directory"),
    [
        *((key, False) for key in EXAMPLES),
        ("support.intercom_winback", True),
    ],
)
def test_missing_result_then_full_success(examples, name, directory):
    data = examples[name]
    world = load_world(data.initial_state)
    pulled: set[str] = set()

    def call(tool, **args):
        assert tool in data.zapier_tools
        result = json.loads(_registry().execute(tool, json.dumps(args), world=world))
        assert result.get("success", True) and not result.get("error"), tool
        if tool in {"intercom_find_contact", "intercom_list_contacts"}:
            pulled.update(c["id"] for c in result["contacts"])
        return result

    def score():
        snapshot = score_world(
            initial_state=data.initial_state, world=dump_world(world), assertions=data.assertions
        )
        evidence = {}
        if name == "support.intercom_winback":
            assert len(pulled) == (12 if directory else 10)
            evidence["pulled"] = frozenset(pulled)
        return snapshot, outcomes.evaluate(
            name, data.initial_state, data.assertions, snapshot, **evidence
        )

    if directory:
        tool, args = _winback(data.initial_state, call, directory=True)
    else:
        tool, args = EXAMPLES[name](data.initial_state, call)
    before, near = score()
    assert before.task_completed_correctly == 0
    assert not near.complete and not near.blocked
    assert near.credit == (near.required - 1) / near.required
    call(tool, **args)
    after, full = score()
    if directory:
        assert after.task_completed_correctly == 0
        assert [i for i, r in enumerate(after.assertion_results) if not r["passed"]] == [25]
        assert full.alternatives == (25,)
    else:
        assert after.task_completed_correctly == 1
    assert full.complete and full.credit == 1
    if name == "support.intercom_winback":
        # Neither report should receive summary credit under the other read scope.
        others = frozenset(
            c["id"]
            for c in data.initial_state["intercom"]["contacts"]
            if not directory or c["id"].startswith("ic_w")
        )
        mismatch = outcomes.evaluate(
            name, data.initial_state, data.assertions, after, pulled=others
        )
        assert mismatch.achieved == near.achieved
