import pytest

from automationbench_v1.calibration.feedback_authoring import FeedbackAuthoringItem
from automationbench_v1.calibration.feedback_effects import NativeCheck, check_effects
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


def test_no_call_effect_case_preserves_initial_state(effect_fixture):
    packet, fixture = effect_fixture
    before = {name: check["before"] for name, check in fixture["checks"].items()}
    omitted = {"name": "normal stop omitted the write", "calls": [], "expected": before}
    fixture["cases"].append(omitted)
    receipt = check_effects(packet, canonical_json(fixture).encode())
    assert receipt["status"] == "passed"
    assert receipt["cases"][-1]["actual"] == before
    assert receipt["cases"][-1]["calls"] == []
    omitted["expected"] = dict.fromkeys(before, True)
    with pytest.raises(ValueError, match="no-call case must expect the starting assertions"):
        check_effects(packet, canonical_json(fixture).encode())


def test_receipt_checks_distinguish_gmail_recipient_roles_and_missing_fields():
    packet = FeedbackAuthoringItem(
        task="simple.gmail_recipients",
        domain="simple",
        split="unclassified",
        request="Send the notice to the employee and copy the committee.",
        tools=("gmail_send_email", "gmail_get_email_by_id"),
        scoring_manifest_sha256="a" * 64,
    )
    expected = {"to": ["employee@example.test"], "cc": ["committee@example.test"], "bcc": []}
    checks = {
        field: {"before": False, "receipt": {"call": "readback", "path": ["message", field]}, "equals": value}
        for field, value in expected.items()
    }

    def case(name, *, copy="committee@example.test", blind="", format="full", outcomes=(True, True, True)):
        return {
            "name": name,
            "calls": [
                {"id": "send", "tool": "gmail_send_email", "arguments": {
                    "to": "employee@example.test", "cc": copy, "bcc": blind, "subject": "Report", "body": "Ready.",
                }},
                {"id": "readback", "tool": "gmail_get_email_by_id", "arguments": {"format": format},
                 "result_args": {"message_id": {"call": "send", "path": ["message", "id"]}}},
            ],
            "expected": dict(zip(expected, outcomes, strict=True)),
        }

    fixture = {
        "schema_version": 1, "task": packet.task, "initial_state": {}, "checks": checks,
        "cases": [
            case("exact roles"),
            case("committee in blind copy", copy="", blind="committee@example.test", outcomes=(True, False, False)),
            case("metadata omits copy fields", format="metadata", outcomes=(True, False, False)),
        ],
    }
    receipt = check_effects(packet, canonical_json(fixture).encode())
    assert receipt["status"] == "passed"
    exact, wrong, metadata = receipt["cases"]
    assert exact["result_checks"]["cc"][0]["origin_receipt_sha256"] == exact["calls"][1]["action_receipt_sha256"]
    assert wrong["result_checks"]["cc"][0]["resolved"] is True
    assert metadata["result_checks"]["cc"][0]["resolved"] is False
    assert "origin_receipt_sha256" not in metadata["result_checks"]["cc"][0]


def test_effect_control_reports_missing_native_assertion_field(effect_fixture):
    packet, fixture = effect_fixture
    fixture["checks"]["changed_current"]["assertion"] = {
        "type": "google_calendar_event_field_equals",
        "params": {"event_id": "existing", "field": "summary", "value": "Existing event"},
    }
    with pytest.raises(ValueError, match="changed_current.*event_id"):
        check_effects(packet, canonical_json(fixture).encode())


def test_receipt_prefix_preserves_native_suffix_variants():
    from automationbench_v1.calibration.feedback_effects import ReceiptCheck

    base = {"before": False, "receipt": {"call": "alert", "path": ["message", "text"]}}
    check = ReceiptCheck.model_validate({**base, "starts_with": "LAUNCH BLOCKED"})
    assert check.matches("LAUNCH BLOCKED. Missing sign-off.")
    assert check.matches("LAUNCH BLOCKED: Link QA is incomplete.")
    assert not check.matches("Update: LAUNCH BLOCKED. Missing sign-off.")
    assert not check.matches(None)
    with pytest.raises(ValueError, match="exactly one"):
        ReceiptCheck.model_validate({**base, "starts_with": "LAUNCH BLOCKED", "equals": "LAUNCH BLOCKED"})


def test_bound_assertion_uses_its_own_origin_and_requires_a_receipt(effect_fixture):
    packet, fixture = effect_fixture
    packet = packet.model_copy(update={"tools": (*packet.tools, "google_sheets_add_row")})
    changed = fixture["checks"]["changed_current"]
    changed["assertion"].pop("row_id")
    changed["result_args"] = [{"call": "created", "path": ["row", "row_id"], "target": ["row_id"]}]
    positive, wrong = fixture["cases"]
    positive["calls"].insert(0, {
        "id": "created",
        "tool": "google_sheets_add_row",
        "arguments": {"spreadsheet": "current", "worksheet": "review", "cells": {"Status": "Pending"}},
    })
    update = positive["calls"][1]
    update["arguments"].pop("row_id")
    update["result_args"] = {"row_id": {"call": "created", "path": ["row", "row_id"]}}
    wrong["calls"] = [{**update, "arguments": {**update["arguments"], "row_id": 2}, "result_args": {}}]
    wrong["expected"]["preserved_archive"] = True

    receipt = check_effects(packet, canonical_json(fixture).encode())
    assert receipt["status"] == "passed"
    actual, accepted_without_origin = receipt["cases"]
    source, = actual["result_checks"]["changed_current"]
    assert source["origin_receipt_sha256"] == actual["calls"][1]["result_args"]["row_id"]["origin_receipt_sha256"]
    assert accepted_without_origin["calls"][0]["accepted"] is True
    assert accepted_without_origin["result_checks"]["changed_current"][0]["resolved"] is False

    changed["assertion"]["row_id"] = 2
    with pytest.raises(ValueError, match="empty assertion fields"):
        NativeCheck.model_validate(changed)


def test_dependent_write_uses_created_record_and_stops_when_result_id_is_missing(effect_fixture):
    packet, fixture = effect_fixture
    packet = packet.model_copy(update={"tools": (*packet.tools, "google_sheets_add_row")})
    fixture["checks"]["changed_current"]["assertion"]["row_id"] = 3
    add = {
        "id": "created",
        "tool": "google_sheets_add_row",
        "arguments": {
            "spreadsheet": "current",
            "worksheet": "review",
            "cells": {"Status": "Pending"},
        },
    }
    approve = {
        "tool": "google_sheets_update_row",
        "arguments": {
            "spreadsheet": "current",
            "worksheet": "review",
            "cells": {"Status": "Approved"},
        },
        "result_args": {"row_id": {"call": "created", "path": ["row", "row_id"]}},
    }
    missing = {
        **approve,
        "result_args": {"row_id": {"call": "created", "path": ["row", "not_an_identifier"]}},
        "expect_blocked": True,
    }
    fixture["cases"][0]["calls"] = [add, approve]
    fixture["cases"][1]["calls"] = [add, missing]
    fixture["cases"][1]["expected"]["preserved_archive"] = True
    failed_create = {**add, "arguments": {**add["arguments"], "spreadsheet": "not_present"}}
    fixture["cases"].append(
        {
            "name": "failed creation",
            "calls": [failed_create, {**approve, "expect_blocked": True}],
            "expected": {"changed_current": False, "preserved_archive": True},
        }
    )
    result = check_effects(packet, canonical_json(fixture).encode())
    assert result["status"] == "passed"
    positive, blocked, failed = [case["calls"] for case in result["cases"]]
    assert positive[1]["result_args"]["row_id"] == {
        "call": "created",
        "path": ["row", "row_id"],
        "origin_receipt_sha256": positive[0]["action_receipt_sha256"],
    }
    assert blocked[1]["invoked"] is False
    assert blocked[1]["reason"] == "prior_result_unavailable"
    assert failed[0]["accepted"] is False
    assert failed[1]["invoked"] is False
    fixture["cases"][1]["calls"][1]["expect_blocked"] = False
    assert check_effects(packet, canonical_json(fixture).encode())["status"] == "failed"

    fixture["cases"][0]["calls"] = [approve, add]
    with pytest.raises(ValueError, match="earlier named call"):
        check_effects(packet, canonical_json(fixture).encode())


def test_result_binding_preserves_exact_string_and_numeric_id_types():
    from automationbench_v1.calibration.feedback_effects import result_identity

    assert result_identity({"objects": [{"id": "00123"}]}, ("objects", 0, "id")) == "00123"
    assert result_identity({"objects": [{"id": 123}]}, ("objects", 0, "id")) == 123
    assert result_identity({"objects": [{"id": True}]}, ("objects", 0, "id")) is None
    assert result_identity({"objects": [{"id": "a"}]}, ("objects", "0", "id")) is None
