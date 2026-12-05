"""CarbonTeq task fixes for natively impossible or hidden-value training tasks (2026-12-05).

Each fix keeps the task's intent; see the comments marked "CarbonTeq task fix" in the task data.
"""

import json

import pytest

import automationbench.rubric.assertions  # noqa: F401  (registers the handlers)
from automationbench.rubric.registry import AssertionRegistry
from automationbench.schema.world import WorldState
from automationbench.tools.zapier.docusign.envelope import docusign_create_envelope_from_template
from automationbench.tools.zapier.gmail.message import gmail_send_email
from automationbench.tools.zapier.twilio.messaging import twilio_send_sms
from automationbench_v1.taskset import AutomationBenchConfig, AutomationBenchTaskset

FIXED_TASKS = (
    "operations.asana_safety_walk_log",
    "operations.asana_basecamp_move_planning",
    "marketing.email_blast_suppression",
    "operations.twilio_facilities_emergency",
    "hr.disciplinary_action_tracking",
    "hr.docusign_policy_acknowledgment",
    "hr.offboarding_multi_system",
    "hr.airtable_skills_matrix",
    "finance.slack_receipt_capture",
)


def check(world: WorldState, assertion: dict) -> bool:
    return AssertionRegistry.check(world, assertion)


def test_created_asana_task_is_followed_by_its_generated_id() -> None:
    world = WorldState()
    created = world.asana.record_action("create_task", {"name": "Quarterly Safety Walk - Warehouse", "tags": ["Safety"]})
    other = world.asana.record_action("create_task", {"name": "Quarterly Safety Walk - Storage"})
    section = {"type": "asana_created_task_in_section", "name": "Quarterly Safety Walk - Warehouse",
               "workspace": "ws_ops", "projects": "proj_facilities", "section": "sec_mar"}
    assert not check(world, section)
    world.asana.record_action("add_task_to_section", {"task_id": other.id, "workspace": "ws_ops",
                                                      "projects": "proj_facilities", "section": "sec_mar"})
    assert not check(world, section)  # another task in the section does not count
    world.asana.record_action("add_task_to_section", {"task_id": created.id, "workspace": "ws_ops",
                                                      "projects": "proj_facilities", "section": "sec_mar"})
    assert check(world, section)
    # a tag set at creation counts; a tag added to another task does not
    assert check(world, {"type": "asana_created_task_has_tag", "name": "Quarterly Safety Walk - Warehouse", "tag": "safety"})
    world.asana.record_action("add_tag_to_task", {"task_id": other.id, "tag": "Audit"})
    assert not check(world, {"type": "asana_created_task_has_tag", "name": "Quarterly Safety Walk - Warehouse", "tag": "Audit"})
    world.asana.record_action("add_tag_to_task", {"task_id": created.id, "tag": "Audit"})
    assert check(world, {"type": "asana_created_task_has_tag", "name": "Quarterly Safety Walk - Warehouse", "tag": "Audit"})


COUNT = r"\b2\s+(?:\w+\s+){0,2}?(?:e-?mail\s+)?address|address(?:es)?\b[^.\n\d]{0,40}?\b2\b(?![\d.,])"


@pytest.mark.parametrize(("body", "expected"), [
    ("Addresses archived: 2", True), ("We archived 2 addresses.", True), ("archived 12 addresses", False),
    ("Total addresses processed: 5, archived 2", False),
])
def test_gmail_body_regex(body: str, expected: bool) -> None:
    world = WorldState()
    gmail_send_email(world, to="ops@company.example.com", subject="Bounces", body=body)
    assertion = {"type": "gmail_message_sent_to_with_body_contains", "to": "ops@company.example.com",
                 "body_contains": [], "body_regex": COUNT}
    assert check(world, assertion) is expected


def test_twilio_body_regex() -> None:
    regex = r"\b2\s+(?:\w+\s+){0,3}?remain|remain\w*\b[^.\n\d]{0,40}?\b2\b(?![\d.,])"
    world = WorldState()
    twilio_send_sms(world, from_number="+15550000000", to_number="+15551119999", message="Remaining: 3, building 2")
    assertion = {"type": "twilio_sms_sent", "to_number": "+15551119999", "body_regex": regex}
    assert not check(world, assertion)
    twilio_send_sms(world, from_number="+15550000000", to_number="+15551119999",
                    message="Remaining facilities emergencies: 2")
    assert check(world, assertion)


def test_row_updated_cell_not_equals() -> None:
    world = WorldState.model_validate({"google_sheets": {"spreadsheets": [{"id": "ss", "title": "T", "worksheets": [
        {"id": "ws", "title": "W", "rows": [{"row_id": 2, "cells": {"Employee": "A", "Status": "Pending"}}]}]}]}})
    assertion = {"type": "google_sheets_row_updated", "spreadsheet_id": "ss", "row_id": 2,
                 "cell_not_equals": {"Status": "Pending"}}
    assert not check(world, assertion)
    world.google_sheets.get_rows_for_worksheet("ss", "ws")[0].cells["Status"] = "Completed"
    assert check(world, assertion)


def test_envelope_sent_to_requires_that_signer() -> None:
    world = WorldState.model_validate({"docusign": {"envelopes": [], "templates": [
        {"template_id": "tmpl_policy_ack", "name": "Policy Acknowledgment Form"}]}})
    docusign_create_envelope_from_template(world, template_id="tmpl_policy_ack", signer_name="Alice Park",
                                           signer_email="alice.park@company.example.com", status="sent")
    assert check(world, {"type": "docusign_envelope_sent", "sent_to": "alice.park@company.example.com"})
    assert not check(world, {"type": "docusign_envelope_sent", "sent_to": "dave.kim@company.example.com"})
    # existing tasks keep the legacy meaning of signer_email (ignored)
    assert check(world, {"type": "docusign_envelope_sent", "signer_email": "dave.kim@company.example.com"})


def test_airtable_fields_contain() -> None:
    world = WorldState.model_validate({"airtable": {"bases": [{"id": "b", "name": "B", "tables": [{"id": "t", "name": "T",
        "records": [{"id": "r", "fields": {"Certified": "No"}}]}]}]}})
    assertion = {"type": "airtable_stored_record_fields", "base_id": "b", "table_id": "t", "record_id": "r",
                 "fields_contain": {"Certified": "yes"}}
    assert not check(world, assertion)
    world.airtable.bases[0]["tables"][0]["records"][0]["fields"]["Certified"] = "Yes (AWS-SA-2026-4412)"
    assert check(world, assertion)


@pytest.mark.parametrize("name", FIXED_TASKS)
def test_fixed_task_loads_and_uses_registered_assertions(name: str) -> None:
    config = AutomationBenchConfig.model_validate({"domains": [name.split(".")[0]], "task_names": [name]})
    (task,) = AutomationBenchTaskset(config).load()
    assertions = task.data.assertions
    assert assertions
    for assertion in assertions:
        assert assertion["type"] in AssertionRegistry._handlers, assertion["type"]
    text = json.dumps(assertions)
    assert "1208765432109876" not in text
    assert '"Processed"' not in text
