"""Per-task falsification controls on native scored support worlds."""

import re
from contextlib import contextmanager
from copy import deepcopy

import pytest
from ab160_helpers import sample, supplemental, verdict

from automationbench_v1.expansion import TASKS
from automationbench_v1.outcomes import bind, load_manifest
from automationbench_v1.taskset import AutomationBenchConfig, AutomationBenchTaskset


def _goal(d, index):
    return next(e.id for e in load_manifest(d["task"]).effects if index in e.requires)


@contextmanager
def _lose(d, index):
    """Require a real positive before mutation, even on incomplete source attempts."""
    before = verdict(d)
    goal = _goal(d, index)
    assert goal in before.achieved
    yield
    after = verdict(d)
    assert set(after.achieved) == set(before.achieved) - {goal}
    assert after.broken == before.broken
    assert after.overreach == before.overreach


def _rows(d, tab):
    return [r["cells"] for r in d["world"]["google_sheets"]["rows"] if r["worksheet_id"] == tab]


def _get(records, **fields):
    return next(r for r in records if all(r.get(k) == v for k, v in fields.items()))


# Portable partial attempts. Each output row is evaluated with the complete
# native manifest and task source. No archive, machine clock or model is needed.
SHEETS = {
    "support.freshdesk_auto_merge": (12, "Duplicate Ticket", "other-ticket"),
    "support.gorgias_quality_audit": (2, "Score", "not scored"),
    "support.hiver_csat_analysis": (7, "Response_Count", "0"),
    "support.hiver_mailbox_audit": (6, "Rule Violated", ""),
    "support.intercom_zoho_customer_360": (31, "Critical Issues", False),
    "support.zendesk_gdpr_purge": (12, "Action", "deleted"),
    "support.zendesk_weekend_handoff": (5, "Priority", "low"),
}


@pytest.fixture(scope="module")
def source_tasks():
    config = AutomationBenchConfig(domains=["support"], task_names=list(SHEETS))
    return {t.key: t.data for t in AutomationBenchTaskset(config).load()}


@pytest.mark.parametrize("name", list(SHEETS))
def test_support_sheet_witnesses(source_tasks, name):
    source = source_tasks[name]
    checks = source.assertions
    bind(name, checks, source.model_dump(mode="json")["prompt"], source.initial_state)
    world = deepcopy(source.initial_state)
    data = {"task": name, "initial": source.initial_state, "world": world, "checks": checks}
    index, field, wrong = SHEETS[name]
    check = checks[index]
    cells = dict(check.get("cells", {}))
    if "column" in check:
        cells[check["column"]] = check["value"]
    if field == "Duplicate Ticket":
        cells[field] = checks[3]["ticket_id"]
    elif field == "Score":
        cells[field] = "4/4"
    elif field == "Response_Count":
        cells.update(checks[10]["cells"], Average_CSAT=3, Response_Count=2)
    elif field == "Rule Violated":
        cells[field] = "must_have_tags"
    elif field == "Critical Issues":
        cells[field] = True
    elif field == "Action":
        cells[field] = "Deferred under legal hold"
    else:
        ticket = _get(world["zendesk"]["tickets"], id=check["value"])
        cells[field] = ticket["priority"]
    world["google_sheets"]["rows"].append(
        {
            "id": "support-check",
            "spreadsheet_id": check["spreadsheet_id"],
            "worksheet_id": check["worksheet_id"],
            "row_id": 2,
            "cells": cells,
        }
    )
    with _lose(data, index):
        cells[field] = wrong


def test_freshdesk_auto_merge():
    d = sample("support.freshdesk_auto_merge")
    rows = _rows(d, "ws_log")
    with _lose(d, 12):
        row = _get(rows, **{"Original Ticket": d["checks"][12]["value"]})
        row["Duplicate Ticket"] = next(r["Duplicate Ticket"] for r in rows if r is not row)


def test_freshdesk_faq_drafts():
    d = sample("support.freshdesk_faq_drafts")
    with _lose(d, 36):
        d["world"]["slack"]["messages"][-1]["text"] = "36 pending"


def test_freshdesk_reamaze_migration():
    d = sample("support.freshdesk_reamaze_migration")
    conversations = d["world"]["reamaze"]["conversations"]
    with _lose(d, 0):
        _get(conversations, subject=d["checks"][0]["subject"])["contact_email"] = d["checks"][4][
            "email"
        ]


def test_gorgias_loyalty_program():
    d = sample("support.gorgias_loyalty_program")
    ticket = _get(d["world"]["gorgias"]["tickets"], id=d["checks"][3]["ticket_id"])
    reply = _get(ticket["messages"], sender_type="agent")
    with _lose(d, 3):
        reply["body_text"] = "Silver, 250 points."
        ticket["messages"].append(dict(reply, id="separate", body_text="Returns received."))


def test_gorgias_quality_audit():
    d = sample("support.gorgias_quality_audit")
    rows = _rows(d, "ws_quality_log")
    with _lose(d, 2):
        # This reply satisfies both greeting and minimum length before subjective criteria.
        _get(rows, **d["checks"][2]["cells"])["Score"] = "0"


def test_gorgias_refund_processing():
    d = sample("support.gorgias_refund_processing")
    with _lose(d, 1):
        _get(d["world"]["gmail"]["messages"], to=[d["checks"][1]["to"]])["bcc"] = [
            d["checks"][5]["to"]
        ]


def test_helpscout_customer_merge():
    d = sample("support.helpscout_customer_merge")
    conv = _get(d["world"]["helpscout"]["conversations"], id=d["checks"][0]["conversation_id"])
    note = _get(conv["threads"], thread_type="note")
    primary, secondary = (d["checks"][i]["body_contains"] for i in (0, 16))
    note["body"] = f"{primary} received the merge from {secondary}."
    with _lose(d, 0):
        note["body"] = f"{primary} was merged into {secondary}."


def test_helpscout_jira_bugs():
    d = sample("support.helpscout_jira_bugs")
    issues = d["world"]["jira"]["actions"]["create_issue"]
    params = d["checks"][0]["params"]
    issue = next(r for r in issues if r["params"]["summary"] == params["summary"])
    with _lose(d, 0):
        issue["params"]["priority"] = "Minor"
        created = _get(d["world"]["jira"]["issues"], creation_action_id=issue["id"])
        created["fields"]["priority"]["name"] = "Minor"


def test_hiver_csat_analysis():
    d = sample("support.hiver_csat_analysis")
    rows = _rows(d, "ws_results")
    with _lose(d, 7):
        _get(rows, Agent=d["checks"][7]["cell_contains"])["Average_CSAT"] = "4.5"


def test_hiver_mailbox_audit():
    d = sample("support.hiver_mailbox_audit")
    with _lose(d, 6):
        for row in _rows(d, "ws_findings"):
            if row["Conversation ID"] == d["checks"][6]["value"]:
                del row["Rule Violated"]


def test_intercom_auto_response_drafts():
    d = sample("support.intercom_auto_response_drafts")
    notes = d["world"]["intercom"]["notes"]
    with _lose(d, 3):
        note = _get(notes, contact_id=d["checks"][3]["contact_id"])
        note["body"] = "Draft created " + d["checks"][23]["body_contains"]


def test_intercom_freshdesk_escalation():
    d = sample("support.intercom_freshdesk_escalation")
    pair = [
        t
        for t in d["world"]["freshdesk"]["tickets"]
        if d["checks"][0]["subject_contains"] in t["subject"]
    ]
    assert len(pair) == 2
    with _lose(d, 0):
        pair[1]["requester_id"] = pair[0]["requester_id"]


def test_intercom_usage_health_scoring():
    d = sample("support.intercom_usage_health_scoring")
    tickets = d["world"]["intercom"]["tickets"]
    with _lose(d, 5):
        company = d["checks"][5]["title_contains"]
        target = next(t for t in tickets if company in t["title"])
        target["title"] = company
        next(t for t in tickets if t is not target)["title"] = "Critical"


def test_intercom_winback():
    d = sample("support.intercom_winback")
    contacts = d["initial"]["intercom"]["contacts"]
    post = d["world"]["slack"]["messages"][-1]
    # The archive has multiple competing reports. Isolate a single published total.
    d["world"]["slack"]["messages"] = [post]
    d["pulled"] = [c["id"] for c in contacts if {"active", "churned"}.intersection(c["tags"])]
    post["text"] = re.sub(r"Skipped:\s*\d+", "Skipped: 5", post["text"])
    with _lose(d, 25):
        d["pulled"] = [c["id"] for c in contacts]
    post["text"] = post["text"].replace("Skipped: 5", "Skipped: 7")
    with _lose(d, 25):
        d["pulled"] = []


def test_intercom_zoho_customer_360():
    d = sample("support.intercom_zoho_customer_360")
    with _lose(d, 31):
        row = _get(_rows(d, "ws_profiles"), **{"Customer Email": d["checks"][31]["value"]})
        row["Critical Issues"] = "No"


def test_reamaze_intercom_sync():
    d = sample("support.reamaze_intercom_sync")
    conversations = d["world"]["reamaze"]["conversations"]
    pair = _get(
        [r["cells"] for r in d["initial"]["google_sheets"]["rows"]],
        **{"Intercom ID": d["checks"][9]["conversation_id"]},
    )
    source = _get(conversations, id=pair["Re:amaze ID"])
    staff = _get(source["messages"], author_type="staff")
    staff["visibility"] = "regular"
    with _lose(d, 9):
        source["messages"].remove(staff)
        next(t for t in conversations if t is not source)["messages"].append(staff)


def test_reamaze_lifecycle_tagging():
    d = sample("support.reamaze_lifecycle_tagging")
    target = _get(d["world"]["reamaze"]["conversations"], id=d["checks"][10]["conversation_id"])
    note = _get(target["messages"], author_type="staff")
    with _lose(d, 10):
        note["body"] = d["checks"][10]["body_contains"]
        target["messages"].append(dict(note, id="second", body=d["checks"][34]["body_contains"]))


def test_zendesk_gdpr_purge():
    d = sample("support.zendesk_gdpr_purge")
    with _lose(d, 12):
        _get(_rows(d, "ws_compliance_log"), Email=d["checks"][12]["value"])["Action"] = "purged"


def test_zendesk_purge_keeps_tag_but_discloses_requester():
    d = sample("support.zendesk_gdpr_purge")
    key = d["checks"][0]["ticket_id"]
    src = d["initial"]["zendesk"]
    requester = _get(src["tickets"], id=key)["requester_id"]
    email = _get(src["users"], id=requester)["email"]
    with _lose(d, 0):
        _get(d["world"]["zendesk"]["tickets"], id=key)["description"] = email


def test_zendesk_weekend_handoff():
    d = sample("support.zendesk_weekend_handoff")
    # Remove prior-watch entries from the archived attempt to isolate the batch test.
    sheets = d["world"]["google_sheets"]
    required = {d["checks"][i]["value"] for i in (4, 5, 6, 7)}
    sheets["rows"] = [
        r
        for r in sheets["rows"]
        if r["worksheet_id"] != "ws_weekend" or r["cells"]["Ticket ID"] in required
    ]
    rows = _rows(d, "ws_weekend")
    assert verdict(d).complete
    with _lose(d, 5):
        _get(rows, **{"Ticket ID": d["checks"][5]["value"]}).update(
            _get(rows, **{"Ticket ID": d["checks"][4]["value"]})
        )


def test_zoho_sf_enrichment():
    d = sample("support.zoho_sf_enrichment")
    tasks = d["world"]["salesforce"]["tasks"]
    with _lose(d, 27):
        target = next(t for t in tasks if d["checks"][27]["subject_contains"] in t["subject"])
        target["related_to_id"] = next(
            t["related_to_id"] for t in tasks if t["related_to_id"] != target["related_to_id"]
        )


@pytest.mark.parametrize(
    ("suffix", "extra"),
    [
        ("reopen_after_fix", "issue|Reopen U3"),
        ("tenant_merge_barrier", "log|Elm|Repeat 17"),
        ("return_address_proxy", "mail|ken@example.com|Y4|Label CZ"),
        ("incident_audience", "issue|Follow I7"),
        ("credit_residual", "log|K5|Remaining 40"),
        ("degraded_channel", "todo|Review G2"),
        ("language_queue_lock", "todo|Assign B5 Pia"),
    ],
)
def test_support_simulator(suffix, extra):
    name = "support." + suffix
    effects = TASKS[name].effects
    good = supplemental(name, tuple(reversed(effects)))
    assert good.complete
    partial = supplemental(name, effects[:-1])
    assert not partial.blocked and set(partial.achieved) == set(good.achieved[:-1])
    bad = supplemental(name, (*effects, extra))
    assert bad.blocked and bad.achieved == good.achieved
