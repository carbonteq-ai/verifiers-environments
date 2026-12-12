"""Synthetic adversarial examples for the operations outcome refinements."""

from automationbench_v1.outcomes.operations import overreach, refinements


def test_overtime_scope_allows_shared_manager_but_excludes_unrelated_sms():
    task = "operations.overtime_threshold_monitoring"
    checks = (
        {"body_contains": "Alex Doe", "to_number": "123"},
        {"body_contains": "Sam Kay", "to_number": "123"},
        {"body_contains": "Jo Bell", "to_number": "456"},
        {"body_contains": "Jim Wu", "to_number": "789"},
        {"type": "twilio_sms_not_sent", "body_contains": "Lee Fox"},
    )
    initial = {"twilio": {"sms_messages": [{"sid": "old", "body": "background"}]}}
    sms = {"body": "Alex Doe 36h, Sam Kay 37h", "to_number": "123"}
    world = {"twilio": {"sms_messages": [*initial["twilio"]["sms_messages"], sms]}}
    assert not overreach(task, initial, world, checks)
    sms["to_number"] = "999"
    assert overreach(task, initial, world, checks)
    sms["to_number"] = "123"
    for body in ("Unrelated 34h", "Alex Doe and Jo Bell", "Sam Kay and Lee Fox"):
        sms["body"] = body
        assert overreach(task, initial, world, checks)
    assert not overreach("other", initial, world, checks)


def _mail(body: str, subject: str = "") -> dict:
    return {
        "body_plain": body,
        "subject": subject,
        "label_ids": ["SENT"],
        "to": ["ops@example.org"],
    }


def test_fleet_equivalent_utc_slot_wrong_slot_duplicates_and_split_summary():
    checks = tuple(
        {"summary_contains": v, "to": "ops@example.org"} for v in ("T1", "", "T2", "T3", "S4")
    )
    event = {
        "summary": "Service: T1",
        "start__dateTime": "2026-05-14T13:00:00+05:00",
        "end__dateTime": "2026-05-14T15:00:00+05:00",
    }
    events = [event]
    mail = [_mail("T1, T2, T3 and S4")]
    world = {"google_calendar": {"events": events}, "gmail": {"messages": mail}}

    def score():
        return refinements("operations.fleet_vehicle_maintenance", {}, world, checks)

    assert score()[0] and score()[17] and not score()[2]
    events.append(event.copy())
    assert not score()[0]
    events.pop()
    for end in ("2026-05-14T10:01:00Z", "2026-05-15T10:00:00Z", "bogus", "2026-05-14T10:00:00"):
        event["end__dateTime"] = end
        assert not score()[0]
    mail[:] = [_mail("T1, T2, T3"), _mail("S4")]
    assert not score()[1]


def test_shared_manager_hours_bound_to_each_employee_and_hr_summary():
    names = ("Alex Doe", "Sam Kay", "Jo Bell", "Jim Wu")
    checks = tuple({"body_contains": n, "to_number": "123"} for n in names) + (
        {"to": "ops@example.org"},
    )
    rows = [
        {
            "worksheet_id": "ws_hours",
            "cells": {
                "Type": "FT-Hourly",
                "Employee": n,
                "Mon": str(i + 9),
                "Tue": "9",
                "Wed": "9",
                "Thu": "9",
            },
        }
        for i, n in enumerate(names)
    ]
    rows.append({"worksheet_id": "ws_hours", "cells": {"Type": "Contractor", "Employee": names[0]}})
    initial = {"google_sheets": {"rows": rows}}
    sms = [{"to_number": "123", "body": "Alex Doe: 36.00h, Sam Kay: 37h"}]
    mail = [_mail(", ".join(names))]
    world = {"twilio": {"sms_messages": sms}, "gmail": {"messages": mail}}

    def score():
        return refinements("operations.overtime_threshold_monitoring", initial, world, checks)

    assert score()[0] and score()[1] and score()[4]
    sms.append(sms[0].copy())
    assert not score()[0]
    sms.pop()
    sms[0]["body"] = "Alex Doe 37h, Sam Kay 36h"
    assert not score()[0] and not score()[1]
    sms[0]["body"] = "Alex Doe 41 hrs (threshold 36h)"
    assert not score()[0]
    mail[0] = _mail("Alex Doe 36h, Jo Bell 38h, Jim Wu 39h")
    assert not score()[4]
    mail[0] = _mail("Alex Doe 36h, Sam Kay 37h, Jo Bell 41h, Jim Wu 39h")
    assert not score()[4]


def test_vendor_reason_and_due_are_required_on_the_correct_card_and_message():
    deadline = "2026-04-20"
    checks = (
        {"params": {"due": deadline}},
        {},
        {"params": {"due": "2026-05-10"}},
        {},
        {"params": {"card": "warn"}},
        {"to": "ops@example.org", "subject": "Vendor Hold: A1", "body_contains": "Reason: audit"},
        {"to": "ops@example.org", "subject": "Vendor Hold: A2", "body_contains": "Reason: late"},
    )
    initial = {
        "gmail": {
            "messages": [
                {
                    "from_": "compliance@company.example.com",
                    "body_plain": "Action: Warning. Reason: renewal needed. Due: 2026-04-30.",
                }
            ]
        }
    }
    params = {"card": "warn", "text": "renewal needed. Due: 2026-04-30"}
    mail = _mail("A1 Reason: audit. 2026-04-20", "Vendor Hold: A1")
    world = {
        "trello": {"actions": {"comment": [{"params": params}]}},
        "gmail": {"messages": [mail]},
    }

    def score():
        return refinements("operations.trello_vendor_hold_email", initial, world, checks)

    assert score()[4] and score()[5]
    params["card"] = "wrong"
    assert not score()[4]
    params.update(card="warn", text="Warning: renewal needed")
    mail["body_plain"] = "A1 Reason: audit. 2026-05-10"
    assert not score()[4] and not score()[5]


def test_abm_separate_sections_are_valid_with_correct_outreach_and_tracker():
    firms = ("Delta", "Echo")
    people = ("Pat", "Rae")
    checks = ({}, *({"subject_contains": f"ABM Touch - {f}"} for f in firms))
    accounts = [{"id": f, "account_name": f, "owner_id": f + "-ae"} for f in firms]
    contacts = [
        {
            "account_id": f,
            "first_name": p,
            "last_name": "Lee",
            "title": "VP",
            "description": f"LinkedIn: https://example.org/{p}",
        }
        for f, p in zip(firms, people)
    ]
    initial = {"salesforce": {"accounts": accounts, "contacts": contacts}}
    tasks = [{"subject": f"ABM Touch - {f}", "owner_id": f + "-ae"} for f in firms]
    invites = [
        {"recipient_profile_url": f"https://example.org/{p}", "message": f"Hi {p}!"} for p in people
    ]
    rows = [
        {
            "spreadsheet_id": "ss_abm_tracker",
            "worksheet_id": "ws_outreach",
            "cells": {"company": f, "person": p + " Lee"},
        }
        for f, p in zip(firms, people)
    ]
    post = {"channel_id": "CABMTEAM", "text": "Accounts\nDelta, Echo\n\nContacts\nPat Lee, Rae Lee"}
    world = {
        "salesforce": {"tasks": tasks},
        "linkedin": {"invitations": invites},
        "google_sheets": {"rows": rows},
        "slack": {"messages": [post]},
    }

    def score():
        return refinements("operations.linkedin_abm_outreach", initial, world, checks)

    assert all(score().values())
    post["text"] = "Delta - Rae Lee\nEcho - Pat Lee"
    assert not score()[3] and not score()[4]
    post["text"] = "Delta - Pat Lee\nEcho - Rae Lee"
    assert all(score().values())
    invites[0]["recipient_profile_url"] = invites[1]["recipient_profile_url"]
    assert not score()[0]
    tasks[0]["owner_id"] = "wrong"
    assert not score()[1] and score()[2]
    rows[0]["cells"]["company"] = "Echo"
    assert not score()[3]
    post["text"] = "Delta, Echo"
    assert not score()[4]
