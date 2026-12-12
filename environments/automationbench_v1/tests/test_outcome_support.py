"""Synthetic counterexamples for reviewed support outcomes."""

import pytest

from automationbench_v1.outcomes.support import refinements


def _sheets(sheet: str, tab: str, *cells: dict) -> dict:
    return {"rows": [{"spreadsheet_id": sheet, "worksheet_id": tab, "cells": c} for c in cells]}


def _slack(text: str) -> dict:
    return {
        "channels": [{"name": "team", "id": "c"}],
        "messages": [{"channel_id": "c", "text": text}],
    }


@pytest.mark.parametrize(
    ("body", "ok"),
    [
        ("Silver with 250 net points after returns.", True),
        ("After returning items your net is $250, placing you in Silver.", True),
        ("Silver after a return. Your $250 net spend earned you 375 points.", False),
        ("Silver after returns, 1250 points.", False),
        ("Silver with 250 points.", False),
    ],
)
def test_loyalty_reply(body: str, ok: bool):
    checks = tuple(
        {"type": "gorgias_ticket_has_message", "ticket_id": "t", "body_contains": term}
        for term in ("Silver", "250", "return")
    )
    initial = {
        "gorgias": {"tickets": [{"id": "t", "customer": {"email": "e"}}]},
        "google_sheets": _sheets(
            "ss_loyalty",
            "ws_order_history",
            {"Customer Email": "e", "Order Value": "$350", "Return Value": "$100"},
        ),
    }
    responses = [
        {"sender_type": "agent", "body_text": body},
        {"sender_type": "agent", "body_text": "return"},
    ]
    world = {"gorgias": {"tickets": [{"id": "t", "messages": responses}]}}
    assert refinements("support.gorgias_loyalty_program", initial, world, checks) == {1: ok}


def test_net_points_use_full_balance_even_when_assertion_is_a_suffix():
    checks = (
        {"type": "google_sheets_row_exists", "value": "e"},
        {"type": "gorgias_ticket_has_message", "body_contains": "850", "ticket_id": "t"},
    )
    initial = {
        "gorgias": {"tickets": [{"id": "t", "customer": {"email": "e"}}]},
        "google_sheets": _sheets(
            "ss_loyalty",
            "ws_order_history",
            {"Customer Email": "e", "Order Value": "$1850", "Return Value": "$0"},
        ),
    }
    for text, ok in (
        ("1,850 points", True),
        ("850 points", False),
        ("5550 points from $1850", False),
    ):
        world = {
            "google_sheets": _sheets(
                "ss_loyalty", "ws_loyalty_log", {"Customer Email": "e", "Details": text}
            ),
            "gorgias": {
                "tickets": [{"id": "t", "messages": [{"sender_type": "agent", "body_text": text}]}]
            },
        }
        assert refinements("support.gorgias_loyalty_program", initial, world, checks) == {
            0: ok,
            1: ok,
        }


def test_refund_draft_and_summary():
    checks = (
        {"type": "gmail_draft_exists_with_body_contains", "to": "a", "body_contains": "22"},
        {"type": "slack_message_exists", "channel_name": "team"},
        {"type": "google_sheets_row_exists", "cells": {"Order Number": "22", "Action": "Draft"}},
    )
    initial = {
        "google_sheets": _sheets(
            "ss_refund_policy",
            "ws_orders",
            {"Order Number": "22", "Amount": "$20.00", "Customer Name": "A"},
        )
    }
    message = {"id": "d", "to": ["a"], "body_plain": "Refund of $20.00 for order 22"}
    row = {"Order Number": "22", "Action": "Draft", "Amount": "$20.00"}
    world = {
        "gmail": {"messages": [message], "drafts": [{"message_id": "d"}]},
        "google_sheets": _sheets("ss_refund_policy", "ws_refund_log", row),
        "slack": _slack("5 drafted, 4 escalated"),
    }
    task = "support.gorgias_refund_processing"
    assert refinements(task, initial, world, checks) == {0: True, 1: True, 2: True}
    message["cc"] = ["b"]
    assert not refinements(task, initial, world, checks)[0]
    message["cc"] = []
    message["body_plain"] = "Order 22 refund $20.001"
    row["Amount"] = "$20.01"
    world["slack"] = _slack("Draft")
    assert refinements(task, initial, world, checks) == {0: False, 1: False, 2: False}
    message["body_plain"] = "Order 220 refund $20.00"
    assert not refinements(task, initial, world, checks)[0]


def test_sync_verifies_pair_and_both_notes():
    task = "support.reamaze_intercom_sync"
    checks = (
        {"type": "google_sheets_row_exists", "column": "Re:amaze ID", "value": "r"},
        {"type": "intercom_conversation_has_note", "conversation_id": "i0"},
    )
    pair = {"Intercom ID": "i0", "Re:amaze ID": "r0"}
    initial = {
        "reamaze": {"conversations": [{"id": "r", "subject": "S", "contact_email": "a"}]},
        "google_sheets": _sheets("ss_sync", "ws_tracker", pair),
    }
    row = {"Intercom ID": "i", "Re:amaze ID": "r", "Subject": "S"}
    contact = {"id": "c", "email": "a"}
    note = {"author_type": "staff", "body": "Reopened"}
    world = {
        "google_sheets": _sheets("ss_sync", "ws_tracker", pair, row),
        "intercom": {
            "contacts": [contact],
            "conversations": [
                {"id": "i", "title": "S", "contact_ids": ["c"]},
                {
                    "id": "i0",
                    "conversation_parts": [{"part_type": "note", "body": "Status now open"}],
                },
            ],
        },
        "reamaze": {"conversations": [{"id": "r0", "messages": [note]}]},
    }
    assert refinements(task, initial, world, checks) == {0: True, 1: True}
    contact["email"] = "b"
    note["author_type"] = "customer"
    assert refinements(task, initial, world, checks) == {0: False, 1: False}
    contact["email"] = "a"
    row["Intercom ID"] = "other"
    assert not refinements(task, initial, world, checks)[0]


def test_escalation_same_subject_requires_both_requesters():
    task = "support.intercom_freshdesk_escalation"
    checks = (
        {"type": "freshdesk_ticket_exists", "subject_contains": "Outage", "priority": 3},
        {"type": "slack_message_exists", "channel_name": "team"},
    )
    initial = {
        "intercom": {
            "contacts": [{"id": i, "email": i} for i in "ab"],
            "conversations": [{"id": i, "contact_ids": [i], "title": "Outage"} for i in "ab"],
        }
    }
    tickets = [
        {"id": i, "requester_id": "f" + i, "subject": "L2 Outage", "priority": 3} for i in "ab"
    ]
    world = {
        "freshdesk": {"contacts": [{"id": "f" + i, "email": i} for i in "ab"], "tickets": tickets},
        "slack": _slack("Escalations: 8"),
    }
    assert refinements(task, initial, world, checks) == {0: True, 1: True}
    tickets[1]["requester_id"] = "fa"
    world["slack"] = _slack("Escalated at 8:08")
    assert refinements(task, initial, world, checks) == {0: False, 1: False}
