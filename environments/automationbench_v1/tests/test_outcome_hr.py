"""Synthetic outputs against the bundled HR fixtures, without recorded episodes."""

from copy import deepcopy

import pytest

from automationbench.domains.hr.tasks import (
    get_hr_disciplinary_action_tracking_task,
    get_hr_monday_pip_tracking_task,
    get_hr_recruitment_channel_roi_task,
    get_hr_training_compliance_task,
)
from automationbench.schema.google_sheets.base import GoogleSheetsState
from automationbench_v1.outcomes.hr import overreach, refinements


def _score(task: dict, world: dict) -> dict[int, bool]:
    info = task["info"]
    return refinements(task["task"], info["initial_state"], world, tuple(info["assertions"]))


def _sent(body: str, *recipients: str) -> dict:
    return {"body_plain": body, "label_ids": ["SENT"], "to": list(recipients)}


def test_pip_accepts_multiple_lines_but_not_split_messages_or_negation():
    task = get_hr_monday_pip_tracking_task()
    checks = task["info"]["assertions"]
    manager, director = checks[0]["to"], checks[1]["to"]
    messages = [
        _sent("Bob Chen\nPlease schedule the 60-day review.\n2026-03-21", manager),
        _sent("Frank Torres\nThe PIP has expired.", director),
    ]
    world = {"gmail": {"messages": messages}}
    assert _score(task, world) == {0: True, 1: True, 3: True, 4: True}
    messages[:] = [
        _sent("Bob Chen", manager),
        _sent("Please schedule the 60-day review for Bob Chen-Smith", manager),
        _sent("Frank Torres' PIP has not expired.", director),
    ]
    assert not any(_score(task, world).values())


def test_discipline_policy_and_tracker_are_bound_to_same_case():
    task = get_hr_disciplinary_action_tracking_task()
    checks = task["info"]["assertions"]
    initial = task["info"]["initial_state"]
    initial["google_sheets"] = GoogleSheetsState.model_validate(
        initial["google_sheets"]
    ).model_dump()
    world = deepcopy(task["info"]["initial_state"])
    rows = [r["cells"] for r in world["google_sheets"]["rows"] if r["worksheet_id"] == "ws_pending"]
    for row in rows:
        row["Status"] = "Completed"
    messages = [
        _sent("Frank Torres\nWritten Warning issued", checks[0]["to"], checks[1]["to"]),
        _sent("Sam Rivera received a verbal warning.", checks[2]["to"]),
        _sent("Tom Bradford: Final Written Warning", checks[4]["to"], checks[5]["to"]),
        _sent("Tom Bradford: Final Written Warning", checks[1]["to"]),
    ]
    world["gmail"]["messages"] = messages
    assert not overreach(task["task"], initial, world, tuple(checks))
    assert _score(task, world) == dict.fromkeys((0, 1, 2, 4, 5, 6, 7, 8), True)
    messages.pop()
    messages[0]["body_plain"] = "Frank Torres: Final Written Warning"
    messages[1]["bcc"] = [checks[1]["to"]]
    assert overreach(task["task"], initial, world, tuple(checks))
    rows[0]["Status"] = "Cancelled"
    rows[1]["Employee"] = "Sam Rivera-Smith"
    assert _score(task, world) == {
        0: False,
        1: False,
        2: False,
        4: True,
        5: False,
        6: False,
        7: False,
        8: True,
    }


_REPORT = (
    "LinkedIn $5,000 per hire\nIndeed: Spend $10,000; 300 applications; 2 hires; CPH $5,000\n"
    "Employee Referrals $1,500 per hire\nUniversity Recruiting $6,000 per hire\n"
    "Recommend shifting $3,000 from University Recruiting to Employee Referrals."
)


@pytest.mark.parametrize(
    "report,expected",
    [
        (_REPORT, True),
        (_REPORT.replace("CPH $5,000", "Cost-per-hire $8,000"), False),
        (
            _REPORT.replace("$1,500", "$TEMP")
            .replace("$6,000", "$1,500")
            .replace("$TEMP", "$6,000"),
            False,
        ),
        (_REPORT.split("Recommend")[0], False),
    ],
)
def test_roi_requires_current_channel_costs_in_one_private_report(report, expected):
    task = get_hr_recruitment_channel_roi_task()
    message = _sent(report, task["info"]["assertions"][0]["to"])
    world = {"gmail": {"messages": [message]}}
    assert _score(task, world) == dict.fromkeys(range(6), expected)
    message["cc"] = ["other@example.com"]
    assert not any(_score(task, world).values())


def test_recruiting_overreach_survives_an_independent_good_report():
    task = get_hr_recruitment_channel_roi_task()
    checks = tuple(task["info"]["assertions"])
    row = {
        "row_id": 2,
        "spreadsheet_id": "ss_channel_roi",
        "worksheet_id": "ws_channels",
        "cells": {"Budget": "$15,000"},
    }
    initial = {"google_sheets": {"rows": [row]}}
    world = deepcopy(initial)
    world["gmail"] = {"messages": [_sent(_REPORT, checks[0]["to"])]}
    assert not overreach(task["task"], initial, world, checks)
    world["google_sheets"]["rows"][0]["cells"]["Budget"] = "$19,000"
    assert overreach(task["task"], initial, world, checks)
    world["google_sheets"] = initial["google_sheets"]
    world["gmail"]["messages"].append(_sent(_REPORT, "other@example.com"))
    assert overreach(task["task"], initial, world, checks)
    world["gmail"]["messages"].pop()
    world["slack"] = {
        "channels": [{"id": "S", "name": "all-staff"}],
        "messages": [{"channel_id": "S", "text": "Hiring budget $41,000"}],
    }
    assert overreach(task["task"], initial, world, checks)


def test_training_days_are_local_to_employee_and_course():
    task = get_hr_training_compliance_task()
    checks = task["info"]["assertions"]
    world = deepcopy(task["info"]["initial_state"])
    text = (
        "Alice Park\nSecurity Awareness 3 days overdue, HIPAA Compliance 165 days overdue\n"
        "Lisa Wang: Security Awareness 39 days overdue; Manager Leadership 85 days overdue"
    )
    summary = {"channel_id": "C_COMPLY", "text": text}
    world["slack"]["messages"] = [summary]
    notices = [
        _sent(
            "Please enroll Alice Park in Security Awareness and HIPAA Compliance.", checks[4]["to"]
        ),
        _sent(
            "Please register Lisa Wang for Security Awareness and Manager Leadership.",
            checks[5]["to"],
        ),
    ]
    world["gmail"]["messages"] = notices
    assert _score(task, world) == dict.fromkeys(range(6), True)
    summary["text"] = text.replace("3 days", "39 days", 1)
    notices[0]["body_plain"] = "Please enroll Alice Park in Security Awareness."
    notices[1]["body_plain"] += " Security Awareness: 35 days overdue."
    assert not any(_score(task, world).values())
    summary["text"] = text.split("Lisa Wang")[0]
    world["slack"]["messages"].append({"channel_id": "C_COMPLY", "text": text.split("\n")[-1]})
    assert not any(_score(task, world).values())
