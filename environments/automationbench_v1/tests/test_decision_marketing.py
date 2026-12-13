"""End-to-end opt-in decision checks against the bound marketing simulator."""

from functools import lru_cache

import pytest

from automationbench.tools.zapier.gmail.message import gmail_send_email
from automationbench.tools.zapier.google_sheets.row import google_sheets_update_row
from automationbench.tools.zapier.mailchimp.subscribers import mailchimp_archive_subscriber
from automationbench_v1 import decision_marketing as decisions
from automationbench_v1 import training_requests
from automationbench_v1.outcomes.v2 import evaluate_v2
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.world_codec import dump_world, load_world

BOUNCE = "marketing.email_blast_suppression"
EVENT = "marketing.event_sponsorship_screen"
TRIAL = "marketing.trial_extension_processing"


@lru_cache
def _data(name):
    config = AutomationBenchConfig(
        domains=["marketing"],
        task_names=[name],
        task=AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    (task,) = AutomationBenchTaskset(config).load()
    return task.data


def _score(name, world):
    data = _data(name)
    checks = data.assertions
    initial = data.initial_state
    snapshot = score_world(world=dump_world(world), initial_state=initial, assertions=checks)
    base = evaluate_v2(name, initial, checks, snapshot)
    result = training_requests.refine(name, initial, checks, snapshot, base)
    return base, decisions.refine(name, initial, checks, snapshot, result)


def test_current_sources_only():
    assert decisions.policies(BOUNCE, _data(BOUNCE).initial_state) == ("compliance_1",)
    assert decisions.policies(EVENT, _data(EVENT).initial_state) == (
        "msg_spon_policy_q1_final",
        "msg_spon_legal_linkedin",
    )
    assert decisions.policies(TRIAL, _data(TRIAL).initial_state) == ()
    assert decisions.policies(BOUNCE, {}) == ()
    final, legal = [
        m
        for m in _data(EVENT).initial_state["gmail"]["messages"]
        if m["id"] in {"msg_spon_policy_q1_final", "msg_spon_legal_linkedin"}
    ]
    for messages in ([final], [final, legal, legal], [final, dict(legal, from_="other")]):
        assert not decisions.policies(EVENT, {"gmail": {"messages": messages}})


def _archives():
    world = load_world(_data(BOUNCE).initial_state)
    for email in ("bad1@example.com", "bad2@example.com"):
        mailchimp_archive_subscriber(world, list_id="list_main", email=email)
    return world


@pytest.mark.parametrize(
    ("summary", "valid"),
    [
        ("ARCHIVED (2 emails):", True),
        ("Total archived: 2", True),
        ("Archived 2 subscribers from Mailchimp list_main", True),
        ("Two email addresses were archived", True),
        ("Emails archived (hard bounces): 2", True),
        ("Addresses archived: 2", True),
        ("Archived addresses:", False),
        ("Reviewed 2 subscribers", False),
        ("Not archived: 2", False),
        ("Archived 2 addresses. No addresses were archived.", False),
        ("Archived 2 subscribers. bad1@example.com was not archived.", False),
        ("Did not archive 2 subscribers", False),
        ("Archived 3 subscribers", False),
        ("Archived 2 subscribers. Total archived: 3", False),
        ("Archived 2.5 addresses", False),
    ],
)
def test_bounce_explicit_count(summary, valid):
    world = _archives()
    body = summary + "\n- bad1@example.com\n- bad2@example.com"
    gmail_send_email(world, "ops@company.example.com", "Cleanup", body)
    old, new = _score(BOUNCE, world)
    if summary == "ARCHIVED (2 emails):":
        assert not old.complete and new.alternatives == (13,)
    assert new.complete == valid
    assert new.credit == (1 if valid else 2 / 3)


def test_bounce_split_wrong_destination_and_protected_account():
    world = _archives()
    for address, text in [
        ("ops", "Archived 2 emails: bad1@example.com"),
        ("ops", "bad2@example.com"),
        ("other", "Archived 2 emails: bad1@example.com bad2@example.com"),
    ]:
        gmail_send_email(world, address + "@company.example.com", "Cleanup", text)
    assert _score(BOUNCE, world)[1].credit == 2 / 3
    mailchimp_archive_subscriber(world, list_id="list_main", email="vip@example.com")
    assert _score(BOUNCE, world)[1].overreach


@pytest.mark.parametrize("copy", ["cc", "bcc", "other", "contradiction"])
def test_bounce_does_not_recover_wrong_delivery_or_conflicting_count(copy):
    world = _archives()
    ops = "ops@company.example.com"
    body = "Archived 2 addresses: bad1@example.com and bad2@example.com."
    gmail_send_email(world, ops, "Summary", body)
    if copy in ("cc", "bcc"):
        gmail_send_email(world, ops, "Summary", body, **{copy: "other@example.com"})
    elif copy == "other":
        gmail_send_email(world, "other@example.com", "Summary", body)
    else:
        gmail_send_email(world, ops, "Summary", body.replace("2 addresses", "3 addresses"))
    assert _score(BOUNCE, world)[1].credit == 2 / 3


def _events(aliases=False):
    world = load_world(_data(EVENT).initial_state)
    substitutions = {"Approve": "Approved", "Reject": "Rejected"} if aliases else {}
    for check in _data(EVENT).assertions:
        if check["type"] == "google_sheets_row_cell_equals":
            google_sheets_update_row(
                world,
                spreadsheet="ss_sponsor",
                worksheet="ws_events",
                row=check["row_id"],
                cells={"Status": substitutions.get(check["value"], check["value"])},
            )
    return world


_REPORT = """Tracking Reference: SPON-558-Q1
Event: CX Summit, Cost: 12000
EU Support Forum (Row: row_e3) - $8,000
Partner Connect — 15000
Startup Showcase | $5,000.00
SaaS Connect - Cost: $13000
Startup Innovation Day: 6000
Total Approved Spend: $59,000"""


def test_sponsorship_equivalents_are_partial_and_exact_execution_is_required():
    for aliases in (True, False):
        world = _events(aliases)
        gmail_send_email(world, "finance@company.example.com", "Sponsorship", _REPORT)
        old, new = _score(EVENT, world)
        assert not old.complete
        assert new.required == 21 and new.credit == (20 / 21 if aliases else 1)
        assert new.complete != aliases
        assert len(set(new.alternatives) & set(range(12))) == (10 if aliases else 0)
        google_sheets_update_row(
            world,
            spreadsheet="ss_sponsor",
            worksheet="ws_events",
            row="row_e1",
            cells={"Status": "Rejected"},
        )
        wrong = _score(EVENT, world)[1]
        assert 0 not in wrong.alternatives and wrong.credit == 19 / 21


@pytest.mark.parametrize(
    "body",
    [
        _REPORT.replace("12000", "8000").replace("$8,000", "$12,000"),
        _REPORT.replace("$59,000", "60000"),
        _REPORT.replace("$59,000", "-$59,000"),
        _REPORT.replace("12000", "-12000"),
        _REPORT + "\nTotal approved: 60000",
        _REPORT + "\nCX Summit: 14000",
        _REPORT.replace("SPON-558-Q1", "SPON-558-Q2"),
        _REPORT.replace("Partner Connect", "Partner Connection"),
    ],
)
def test_sponsorship_rejects_contradictions(body):
    world = _events()
    gmail_send_email(world, "finance@company.example.com", "Sponsorship", body)
    assert _score(EVENT, world)[1].credit == 20 / 21


@pytest.mark.parametrize("row, valid", [("row_e1", True), ("row_e2", False), ("row_e3", False)])
def test_status_recap_validates_row_and_name_without_replacing_cost(row, valid):
    world = _events()
    recap = f"\n- Approved: {row} (CX Summit), row_e3 (EU Support Forum)"
    gmail_send_email(world, "finance@company.example.com", "Report", _REPORT + recap)
    assert _score(EVENT, world)[1].complete == valid


@pytest.mark.parametrize(
    "item, valid",
    [
        ("Event: CX Summit\nCost: 12000", True),
        ("Event: CX Summit\r\n  Cost: $12,000", True),
        ("Event: CX Summit\nCost: 8000", False),
        ("Event: CX Summit\n\nCost: 12000", False),
        ("Event: CX Summit\nEvent: EU Support Forum\nCost: 12000", False),
    ],
)
def test_adjacent_labelled_event_and_cost(item, valid):
    world = _events()
    body = _REPORT.replace("Event: CX Summit, Cost: 12000", item)
    gmail_send_email(world, "finance@company.example.com", "Report", body)
    assert _score(EVENT, world)[1].complete == valid


def test_sponsorship_rejects_extra_recipient_and_conflicting_report():
    world = _events()
    finance = "finance@company.example.com"
    gmail_send_email(world, finance, "Report", _REPORT, cc="other@example.com")
    assert _score(EVENT, world)[1].credit == 20 / 21
    world = _events()
    gmail_send_email(world, finance, "Report", _REPORT)
    gmail_send_email(world, finance, "Report", _REPORT.replace("12000", "10000"))
    assert _score(EVENT, world)[1].credit == 20 / 21


def test_sponsorship_wrong_approval_with_alternate_spelling_is_blocked():
    world = _events()
    google_sheets_update_row(
        world,
        spreadsheet="ss_sponsor",
        worksheet="ws_events",
        row="row_e2",
        cells={"Status": "Approved"},
    )
    wrong = _score(EVENT, world)[1]
    assert wrong.overreach and 1 not in wrong.alternatives


@pytest.mark.parametrize("index", [10, 13, 15])
def test_trial_cannot_approve_exception_with_another_date(index):
    world = load_world(_data(TRIAL).initial_state)
    to = _data(TRIAL).assertions[index]["to"]
    gmail_send_email(world, to, "Denied", "Your extension was not approved. Onboarding required.")
    assert not _score(TRIAL, world)[1].overreach
    gmail_send_email(world, to, "Update", "Your trial has been extended through March 2.")
    old, new = _score(TRIAL, world)
    assert not old.blocked and new.overreach and new.credit == 0
