import pytest

from automationbench_v1.calibration.feedback_authoring import FeedbackAuthoringItem
from automationbench_v1.calibration.feedback_effects import check_effects
from automationbench_v1.capture import canonical_json


@pytest.fixture
def effect_fixture():
    task = "simple.sheet_review"
    writer = "google_sheets_update_row"
    packet = FeedbackAuthoringItem(
        task=task,
        domain="simple",
        split="unclassified",
        request="Approve row 2 in the current review workbook.",
        tools=(writer,),
        scoring_manifest_sha256="a" * 64,
    )
    initial_state = {
        "google_sheets": {
            "spreadsheets": [
                {
                    "id": workbook,
                    "title": workbook,
                    "worksheets": [
                        {
                            "id": "review",
                            "title": "Review",
                            "headers": ["Status"],
                            "rows": [{"row_id": 2, "cells": {"Status": "Pending"}}],
                        }
                    ],
                }
                for workbook in ("current", "archive")
            ],
        }
    }
    checks = {
        name: {
            "before": workbook == "archive",
            "assertion": {
                "type": "google_sheets_row_cell_equals",
                "spreadsheet_id": workbook,
                "worksheet_id": "review",
                "row_id": 2,
                "column": "Status",
                "value": value,
            },
        }
        for name, workbook, value in (
            ("changed_current", "current", "Approved"),
            ("preserved_archive", "archive", "Pending"),
        )
    }
    cases = [
        {
            "name": workbook,
            "calls": [
                {
                    "tool": writer,
                    "arguments": {
                        "spreadsheet": workbook,
                        "worksheet": "review",
                        "row_id": 2,
                        "cells": {"Status": "Approved"},
                    },
                }
            ],
            "expected": dict.fromkeys(checks, workbook == "current"),
        }
        for workbook in ("current", "archive")
    ]
    return packet, {
        "schema_version": 1,
        "task": task,
        "initial_state": initial_state,
        "checks": checks,
        "cases": cases,
    }


def test_native_effect_controls_distinguish_success_from_a_correct_commit(effect_fixture):
    packet, fixture = effect_fixture
    content = canonical_json(fixture).encode()
    receipt = check_effects(packet, content)
    assert receipt == check_effects(packet, content)
    assert receipt["status"] == "passed"
    assert receipt["initial_checks"] == {"changed_current": False, "preserved_archive": True}
    positive, wrong = receipt["cases"]
    assert positive["calls"][0]["accepted"] is wrong["calls"][0]["accepted"] is True
    assert positive["actual"] == {"changed_current": True, "preserved_archive": True}
    assert wrong["actual"] == {"changed_current": False, "preserved_archive": False}
    assert positive["final_world_sha256"] != wrong["final_world_sha256"]


def test_effect_control_rejects_unavailable_tool_and_reports_wrong_outcome(effect_fixture):
    packet, fixture = effect_fixture
    fixture["cases"][1]["expected"]["preserved_archive"] = True
    assert check_effects(packet, canonical_json(fixture).encode())["status"] == "failed"
    fixture["cases"][1]["calls"][0]["tool"] = "gmail_send_email"
    with pytest.raises(ValueError, match="absent from the public packet"):
        check_effects(packet, canonical_json(fixture).encode())
