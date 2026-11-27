import json

import pytest

from automationbench_v1.calibration.feedback_authoring import build_feedback_authoring_batches
from automationbench_v1.feedback_contracts import (
    ExactMiss,
    FeedbackContract,
    Source,
    has_populated_sheet_row,
    has_single_gmail_to,
    normalize_sheet_payload_field,
    parse_sheet_payload,
    validate_feedback_tools,
    validate_proposal_binding,
    validate_scoring_binding,
)


@pytest.mark.parametrize("to,count", [
    ("lee@example.test", 1),
    (" , lee@example.test, ", 1),
    ("lee@example.test, extra@example.test", 2),
    ("lee@example.test,lee@example.test", 2),
    (" , , ", 0),
])
def test_single_gmail_to_matches_stored_native_entries(to, count):
    from automationbench.tools.zapier.gmail.message import gmail_send_email

    from automationbench_v1.world_codec import load_world

    world = load_world({})
    gmail_send_email(
        world, to=to, subject="Example", body="Example",
        cc="team@example.test", bcc="audit@example.test",
    )
    message = world.gmail.messages[-1]
    assert len(message.to) == count
    assert has_single_gmail_to(to) is (count == 1)
    assert message.cc == ["team@example.test"] and message.bcc == ["audit@example.test"]


@pytest.mark.parametrize(
    ("alias", "payload", "populated"),
    [
        ("add", {}, False),
        ("add", {"cells": "{}"}, False),
        ("add", {"cells": "[]"}, False),
        ("add", {"cells": {"Value": "  "}}, False),
        ("add", {"cells": {"Value": "x", "value": ""}}, False),
        ("add", {"cells": "{invalid"}, False),
        ("add", {"cells": {"Value": 0}}, True),
        ("append", {"cells": [], "row_data": "[false]"}, True),
        ("add", {"row": {"Value": 0}, "values": "{}"}, False),
        ("append", {"row": {"Value": 0}, "values": "{}"}, True),
    ],
)
def test_populated_sheet_row_follows_native_alias_order(alias, payload, populated):
    from automationbench.tools.zapier.google_sheets.row import google_sheets_add_row, google_sheets_append_row

    from automationbench_v1.world_codec import load_world

    tool = google_sheets_add_row if alias == "add" else google_sheets_append_row
    world = load_world({
        "google_sheets": {
            "spreadsheets": [{"id": "workbook", "title": "Example"}],
            "worksheets": [{"id": "sheet", "spreadsheet_id": "workbook", "title": "Data", "headers": ["Value"]}],
        },
    })
    native = json.loads(tool(world, spreadsheet="workbook", worksheet="sheet", **payload))
    value = native.get("row", {}).get("cells", {}).get("Value")
    assert (bool(value.strip()) if isinstance(value, str) else value is not None) is populated
    assert has_populated_sheet_row(tool.__name__, payload) is populated


def entry(n, split="unclassified"):
    return {
        "task": f"test.task_{n}",
        "domain": "test",
        "split": split,
        "request": "Read the records.",
        "tools": ["zendesk_get_tickets"],
        "scoring_manifest_sha256": "a" * 64,
    }


def test_unavailable_evidence_cannot_coexist_with_an_executable_action_for_the_same_tool(action_payload):
    action_payload["writes"] = [{
        "tools": ["zendesk_update_ticket"],
        "requires": ["tickets"],
        "instruction": "Wait for the conversation contents.",
        "unavailable_evidence": "The public tools only expose metadata.",
    }]
    with pytest.raises(ValueError, match="an action cannot propose a writer held for unavailable evidence"):
        FeedbackContract.model_validate(action_payload)


def test_unavailable_evidence_cannot_be_required_as_a_write_handoff(action_payload):
    action_payload["actions"] = []
    action_payload["writes"] = [
        {
            "tools": ["zendesk_update_ticket"],
            "requires": ["tickets"],
            "instruction": "Wait for the conversation contents.",
            "unavailable_evidence": "The public tools only expose metadata.",
        },
        {
            "tools": ["zendesk_add_comment"],
            "requires": [],
            "instruction": "Use the ticket ID from the update.",
            "handoffs": [{
                "from_tool": "zendesk_update_ticket", "result_path": ["ticket", "id"], "argument": "ticket_id",
            }],
        },
    ]
    with pytest.raises(ValueError, match="cannot require a receipt from a writer held"):
        FeedbackContract.model_validate(action_payload)


def test_unscored_proposal_does_not_qualify_as_installed_feedback(action_payload):
    contract = FeedbackContract.model_validate({**action_payload, "scoring_manifest_sha256": None})
    validate_proposal_binding(contract)
    with pytest.raises(ValueError, match="requires an installed scoring manifest"):
        validate_scoring_binding(contract)
    registered = contract.model_copy(update={"task": "simple.airtable_create_contact"})
    with pytest.raises(ValueError, match="omits its installed scoring manifest"):
        validate_proposal_binding(registered)


def test_visible_legacy_gmail_mark_as_read_is_a_feedback_write():
    contract = FeedbackContract.model_validate(
        {
            "schema_version": 1,
            "task": "support.example",
            "scoring_manifest_sha256": "a" * 64,
            "sources": [],
            "writes": [
                {
                    "tools": ["gmail_mark_as_read"],
                    "requires": [],
                    "request_only": True,
                    "instruction": "Mark only the message named in the user request as read.",
                }
            ],
        }
    )
    validate_feedback_tools(contract, {"gmail_mark_as_read"})
    with pytest.raises(ValueError, match="is not visible"):
        validate_feedback_tools(contract, {"gmail_find_email"})


def test_projection_defaults_must_match_native_tool_signature():
    draft = {
        "schema_version": 1,
        "task": "support.example",
        "scoring_manifest_sha256": "a" * 64,
        "sources": [{
            "id": "policy",
            "label": "Escalation policy",
            "fields": {"id": "nonempty_text"},
            "lookup": {"tool": "gmail_find_email", "arguments": {"query": "escalation policy"}},
            "observations": [{
                "tool": "gmail_find_email",
                "rows": ["messages", "*"],
                "default_arguments": {"id": None, "label": None, "include_spam_trash": False},
            }],
        }],
        "writes": [{
            "tools": ["gmail_send_email"],
            "requires": ["policy"],
            "instruction": "Use the applicable policy.",
        }],
    }
    validate_feedback_tools(FeedbackContract.model_validate(draft))
    defaults = draft["sources"][0]["observations"][0]["default_arguments"]
    defaults["label"] = "INBOX"
    with pytest.raises(ValueError, match="different native default for label"):
        validate_feedback_tools(FeedbackContract.model_validate(draft))


def test_authoring_batches_include_reserved_tasks_with_public_inputs_only():
    items = [entry(n, "reserved" if n == 4 else "development") for n in range(11)]
    batches = build_feedback_authoring_batches(items)
    assert [len(batch["tasks"]) for batch in batches] == [10, 1]
    assert batches == build_feedback_authoring_batches(list(reversed(items)))
    assert {item["task"] for batch in batches for item in batch["tasks"]} == {
        item["task"] for item in items
    }
    assert any(task["split"] == "reserved" for task in batches[0]["tasks"])
    for field in ("initial_state", "assertions", "trace", "outcome"):
        with pytest.raises(ValueError):
            build_feedback_authoring_batches([{**items[0], field: {}}])
    with pytest.raises(ValueError, match="duplicate"):
        build_feedback_authoring_batches([items[0], items[0]])


def test_lookup_cannot_be_a_write_or_omit_required_tool_arguments():
    def build(lookup):
        return FeedbackContract.model_validate(
            {
                "schema_version": 1,
                "task": "support.example",
                "scoring_manifest_sha256": "a" * 64,
                "sources": [
                    {
                        "id": "source",
                        "label": "tickets",
                        "fields": {"id": "text"},
                        "observations": [{"tool": "zendesk_get_tickets", "rows": ["tickets", "*"]}],
                        "lookup": {"tool": lookup},
                    }
                ],
                "writes": [
                    {
                        "tools": ["zendesk_update_ticket"],
                        "requires": ["source"],
                        "instruction": "Apply the rules.",
                    }
                ],
            }
        )

    with pytest.raises(ValueError, match="role"):
        validate_feedback_tools(build("zendesk_update_ticket"))
    with pytest.raises(ValueError, match="role"):
        validate_feedback_tools(build("intercom_find_or_create_lead"))
    with pytest.raises(ValueError, match="required"):
        validate_feedback_tools(build("google_sheets_get_spreadsheet_by_id"))
    validate_feedback_tools(build("zendesk_get_tickets"))
    potential_write = build("zendesk_get_tickets").model_dump(mode="json")
    potential_write["writes"][0]["tools"] = ["intercom_find_or_create_lead"]
    validate_feedback_tools(FeedbackContract.model_validate(potential_write))


def test_request_only_must_be_explicit_and_have_no_read_prerequisites():
    write = {
        "tools": ["airtable_create_record"],
        "requires": [],
        "instruction": "Use the contact fields given in the request.",
    }
    base = {
        "schema_version": 1,
        "task": "simple.example",
        "scoring_manifest_sha256": "a" * 64,
        "sources": [],
    }
    with pytest.raises(ValueError, match="explicitly use request_only"):
        FeedbackContract.model_validate({**base, "writes": [write]})
    direct = FeedbackContract.model_validate({**base, "writes": [{**write, "request_only": True}]})
    assert direct.model_dump()["writes"][0]["request_only"] is True
    with pytest.raises(ValueError, match="cannot declare evidence prerequisites"):
        FeedbackContract.model_validate(
            {
                **base,
                "writes": [{**write, "request_only": True, "requires": ["contacts"]}],
            }
        )


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"collection": ["tickets", "*"]}, "cannot contain wildcards"),
        ({"count": ["*", "count"]}, "cannot contain wildcards"),
        ({"count": ["summary", "count"]}, "must share a parent"),
        ({"response_matches": []}, "at least 1"),
        (
            {"response_matches": [{"path": ["status"], "operation": "contains", "value": "none"}]},
            "use equality",
        ),
    ],
)
def test_exact_miss_requires_deterministic_paths_and_equality_markers(changes, message):
    rule = {
        "collection": ["tickets"],
        "count": ["count"],
        "response_matches": [{"path": ["found"], "value": False}],
    }
    with pytest.raises(ValueError, match=message):
        ExactMiss.model_validate(rule | changes)


def test_exact_miss_requires_a_count_path():
    with pytest.raises(ValueError, match="count"):
        ExactMiss.model_validate(
            {"collection": ["tickets"], "response_matches": [{"path": ["found"], "value": False}]}
        )


def test_exact_miss_requires_a_lookup_selector_and_preserves_existing_source_serialization():
    source = {
        "id": "ticket",
        "label": "Selected ticket",
        "fields": {"id": "nonempty_text"},
        "observations": [{"tool": "zendesk_find_ticket", "rows": ["tickets", "*"]}],
        "lookup": {"tool": "zendesk_find_ticket"},
    }
    original = Source.model_validate(source).model_dump_json()
    assert "exact_miss" not in original
    assert Source.model_validate({**source, "exact_miss": None}).model_dump_json() == original
    assert Source.model_validate({**source, "complete_empty": None}).model_dump_json() == original

    exact_miss = {
        "collection": ["data", "tickets"],
        "count": ["data", "total_count"],
        "response_matches": [{"path": ["found"], "value": False}],
    }
    with pytest.raises(ValueError, match="requires a lookup selector"):
        Source.model_validate({**source, "exact_miss": exact_miss})

    with_literal = Source.model_validate(
        {
            **source,
            "lookup": {**source["lookup"], "arguments": {"ticket_id": "123"}},
            "exact_miss": exact_miss,
        }
    )
    assert with_literal.model_dump(mode="json")["exact_miss"]["count"] == ["data", "total_count"]
    with_reference = Source.model_validate(
        {
            **source,
            "lookup": {**source["lookup"], "record_argument": "ticket_id"},
            "reference": {"source": "case", "field": "ticket_id", "result_key": "id"},
            "exact_miss": exact_miss,
        }
    )
    assert with_reference.exact_miss == with_literal.exact_miss


def test_complete_empty_is_an_explicit_collection_policy():
    raw = {
        "id": "policy",
        "label": "Do-not-contact rules",
        "fields": {"id": "text"},
        "observations": [{"tool": "google_sheets_get_many_rows", "rows": ["rows", "*"]}],
        "lookup": {"tool": "google_sheets_get_many_rows", "arguments": {"spreadsheet": "public"}},
        "complete_empty": {
            "collection": ["rows"],
            "count": ["total_count"],
            "response_matches": [{"path": ["success"], "value": True}],
        },
    }
    model = Source.model_validate(raw)
    assert model.model_dump(mode="json")["complete_empty"]["count"] == ["total_count"]
    with pytest.raises(ValueError, match="without exact_miss"):
        Source.model_validate({**raw, "exact_miss": raw["complete_empty"]})
    with pytest.raises(ValueError, match="requires a collection source"):
        Source.model_validate(
            {**raw, "reference": {"source": "record", "field": "id", "result_key": "id"}}
        )


@pytest.fixture
def action_payload():
    return {
        "schema_version": 1,
        "task": "support.example",
        "scoring_manifest_sha256": "a" * 64,
        "sources": [
            {
                "id": "tickets",
                "label": "Tickets",
                "fields": {
                    "id": "nonempty_text",
                    "subject": "text",
                    "description": "nullable_text",
                    "status": "text",
                    "tags": "text_list",
                },
                "observations": [{"tool": "zendesk_get_tickets", "rows": ["tickets", "*"]}],
                "lookup": {"tool": "zendesk_get_tickets"},
            },
            {
                "id": "policy",
                "label": "Tagging policy",
                "fields": {"keyword": "nonempty_text", "tag": "nonempty_text", "note": "text"},
                "observations": [
                    {"tool": "google_sheets_get_many_rows", "rows": ["rows", "*", "cells"]}
                ],
                "lookup": {
                    "tool": "google_sheets_get_many_rows",
                    "arguments": {"spreadsheet": "public_policy", "worksheet": "rules"},
                },
            },
        ],
        "writes": [],
        "actions": [
            {
                "id": "tag_matches",
                "authority": "The request directs tagging according to the published policy.",
                "requires": [],
                "source": "tickets",
                "key": "id",
                "where": [{"path": ["status"], "value": "open"}],
                "rule": {
                    "source": "policy",
                    "keyword_field": "keyword",
                    "text_fields": ["subject", "description"],
                    "value_field": "tag",
                    "existing_field": "tags",
                },
                "calls": [
                    {
                        "tool": "zendesk_update_ticket",
                        "arguments": {"ticket_id": "id"},
                        "fixed": {"comment_public": False},
                        "result_matches": [{"path": ["success"], "value": True}],
                        "collection_argument": "tags",
                        "result_target": ["ticket", "id"],
                        "result_collection": ["ticket", "tags"],
                    }
                ],
                "trigger_tools": ["zendesk_get_tickets"],
                "instruction": "Tag the applicable open tickets and retain existing tags.",
            }
        ],
    }


def test_actions_validate_and_round_trip_with_native_tools(action_payload):
    contract = FeedbackContract.model_validate(action_payload)
    assert contract.writes == ()
    assert contract.actions[0].calls[0].arguments == {"ticket_id": "id"}
    rule = contract.actions[0].rule
    assert rule is not None and rule.text_fields == ("subject", "description")
    assert FeedbackContract.model_validate_json(contract.model_dump_json()) == contract
    validate_feedback_tools(
        contract, {"zendesk_get_tickets", "zendesk_update_ticket", "google_sheets_get_many_rows"}
    )

    action = action_payload["actions"][0]
    action.pop("rule")
    action["calls"] = [
        {
            "tool": "zendesk_get_ticket",
            "arguments": {"ticket_id": "id"},
            "result_matches": [{"path": ["success"], "value": True}],
        }
    ]
    action["trigger_tools"] = ["zendesk_update_ticket"]
    validate_feedback_tools(
        FeedbackContract.model_validate(action_payload),
        {
            "zendesk_get_tickets",
            "zendesk_get_ticket",
            "zendesk_update_ticket",
            "google_sheets_get_many_rows",
        },
    )


def test_empty_actions_preserve_legacy_serialization():
    legacy = {
        "schema_version": 1,
        "task": "simple.example",
        "scoring_manifest_sha256": "a" * 64,
        "sources": [],
        "writes": [
            {
                "tools": ["airtable_create_record"],
                "requires": [],
                "instruction": "Use the contact fields given in the request.",
                "request_only": True,
            }
        ],
    }
    previous_json = json.dumps(legacy, separators=(",", ":"))
    assert FeedbackContract.model_validate(legacy).model_dump_json() == previous_json
    assert (
        FeedbackContract.model_validate({**legacy, "actions": []}).model_dump_json()
        == previous_json
    )
    legacy["writes"][0]["payload_patch"] = None
    assert FeedbackContract.model_validate(legacy).model_dump_json() == previous_json
    with pytest.raises(ValueError, match="at least one write or action"):
        FeedbackContract.model_validate({**legacy, "writes": []})


@pytest.fixture
def payload_patch_contract():
    reader = "google_sheets_get_spreadsheet_by_id"
    return {
        "schema_version": 1,
        "task": "finance.example",
        "scoring_manifest_sha256": "a" * 64,
        "sources": [
            {
                "id": "queue",
                "label": "Queue spreadsheet metadata",
                "fields": {"id": "nonempty_text", "title": "nonempty_text", "worksheets": "present"},
                "observations": [{"tool": reader, "rows": ["spreadsheet"]}],
                "lookup": {"tool": reader, "arguments": {"spreadsheet": "Queue", "includeGridData": True}},
            }
        ],
        "writes": [
            {
                "tools": ["google_sheets_update_row"],
                "requires": ["queue"],
                "instruction": "Update the approved row's status.",
                "payload_patch": {
                    "argument": "cells",
                    "codec": "google_sheets_cells",
                    "source": "queue",
                    "required": {"Status": "Processing", "Confirmed": True, "Attempts": 2},
                },
            }
        ],
    }


def test_payload_patch_round_trips_and_uses_available_native_tools(payload_patch_contract):
    contract = FeedbackContract.model_validate(payload_patch_contract)
    visible = {"google_sheets_get_spreadsheet_by_id", "google_sheets_update_row"}
    validate_feedback_tools(contract, visible)
    with pytest.raises(ValueError, match="is not visible"):
        validate_feedback_tools(contract, visible - {"google_sheets_get_spreadsheet_by_id"})
    assert contract.model_dump(mode="json")["writes"] == payload_patch_contract["writes"]


@pytest.mark.parametrize(
    ("updates", "message"),
    [
        ({"argument": "fields"}, "Input should be 'cells'"),
        ({"codec": "unregistered"}, "Input should be 'google_sheets_cells'"),
        ({"source": "different_source"}, "needs a required spreadsheet source"),
        ({"required": {"Status": "Processing", " status ": "Paid"}}, "distinct after normalization"),
        ({"required": {" __ ": "Processing"}}, "nonempty and distinct"),
        ({"required": {"Status": []}}, "Input should be a valid"),
        ({"required": {"Status": 1.0}}, "Input should be a valid"),
        ({"required": {}}, "at least 1"),
    ],
)
def test_payload_patch_rejects_invalid_payload_contract(payload_patch_contract, updates, message):
    payload_patch_contract["writes"][0]["payload_patch"].update(updates)
    with pytest.raises(ValueError, match=message):
        FeedbackContract.model_validate(payload_patch_contract)


@pytest.mark.parametrize(
    ("updates", "message"),
    [
        ({"tools": ["google_sheets_update_row", "gmail_send_email"]}, "needs one google_sheets_update_row"),
        ({"fixed_arguments": {"cells": "[]"}}, "cannot overlap another argument constraint"),
        ({"allowed_arguments": ["row"]}, "must include every configured argument"),
        (
            {"single_write": {"result_path": ["id"], "result_matches": [{"path": ["success"], "value": True}]}},
            "single-write replacement",
        ),
    ],
)
def test_payload_patch_rejects_conflicting_write_rules(payload_patch_contract, updates, message):
    payload_patch_contract["writes"][0].update(updates)
    with pytest.raises(ValueError, match=message):
        FeedbackContract.model_validate(payload_patch_contract)


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        ({}, "direct named spreadsheet lookup"),
        ({"spreadsheet": "Queue", "id": "other"}, "direct named spreadsheet lookup"),
        ({"spreadsheet": "Queue", "includeGridData": 1}, "direct named spreadsheet lookup"),
        ({"spreadsheet": " "}, "nonempty spreadsheet identity"),
    ],
)
def test_payload_patch_requires_one_explicit_metadata_lookup(payload_patch_contract, arguments, message):
    payload_patch_contract["sources"][0]["lookup"]["arguments"] = arguments
    with pytest.raises(ValueError, match=message):
        FeedbackContract.model_validate(payload_patch_contract)


def test_payload_patch_requires_native_metadata_row(payload_patch_contract):
    payload_patch_contract["sources"][0]["observations"][0]["rows"] = ["worksheets", "*"]
    with pytest.raises(ValueError, match="one direct spreadsheet projection"):
        FeedbackContract.model_validate(payload_patch_contract)


def test_payload_patch_uses_native_field_and_positional_normalization():
    headers = ["Vendor", "Status", "Other Field"]
    assert normalize_sheet_payload_field("   OTHER_field  ") == "other field"
    assert parse_sheet_payload('{" statUs ": "Processing"}', headers) == {"Status": "Processing"}
    assert parse_sheet_payload('["Vendor A","Processing"]', headers) == {
        "Vendor": "Vendor A",
        "Status": "Processing",
    }


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"source": "unknown"}, "unknown action sources"),
        ({"requires": ["unknown"]}, "unknown action sources"),
        ({"requires": ["policy", "policy"]}, "duplicate required sources"),
        ({"key": "subject"}, "must bind the target key"),
        ({"where": [{"path": ["status", "name"], "value": "open"}]}, "declared target field"),
        ({"where": [{"path": ["unknown"], "value": "open"}]}, "declared target field"),
        ({"trigger_tools": []}, "at least 1"),
        (
            {"trigger_tools": ["zendesk_get_tickets", "zendesk_get_tickets"]},
            "duplicate action triggers",
        ),
    ],
)
def test_action_references_and_triggers_are_validated(action_payload, changes, message):
    action_payload["actions"][0].update(changes)
    with pytest.raises(ValueError, match=message):
        FeedbackContract.model_validate(action_payload)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"source": "tickets"}, "separate declared source"),
        ({"source": "unknown"}, "separate declared source"),
        ({"keyword_field": "note"}, "keyword and value must be nonempty_text"),
        ({"value_field": "note"}, "keyword and value must be nonempty_text"),
        ({"text_fields": ["tags"]}, "declared target text fields"),
        ({"text_fields": ["subject", "subject"]}, "text fields must be distinct"),
        ({"existing_field": "description"}, "target text_list"),
    ],
)
def test_action_rule_references_typed_fields(action_payload, changes, message):
    action_payload["actions"][0]["rule"].update(changes)
    with pytest.raises(ValueError, match=message):
        FeedbackContract.model_validate(action_payload)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"arguments": {"ticket_id": "subject"}}, "must bind the target key"),
        ({"arguments": {"ticket_id": "id", "comment": "tags"}}, "bind declared text fields"),
        ({"arguments": {"ticket_id": "id", "comment": "description"}}, "bind declared text fields"),
        ({"arguments": {"ticket_id": "id", "comment": "unknown"}}, "bind declared text fields"),
        ({"fixed": {"ticket_id": "literal"}}, "must be distinct"),
        ({"fixed": {"tags": "literal"}}, "must be distinct"),
        ({"collection_argument": "ticket_id"}, "must be distinct"),
        ({"collection_argument": None}, "returned collection requires"),
        ({"result_matches": []}, "at least 1"),
    ],
)
def test_action_call_requires_unambiguous_target_bindings(action_payload, changes, message):
    action_payload["actions"][0]["calls"][0].update(changes)
    with pytest.raises(ValueError, match=message):
        FeedbackContract.model_validate(action_payload)


def test_action_rejects_nontext_keys_unruled_collections_and_duplicate_actions(action_payload):
    action = action_payload["actions"][0]
    action_payload["sources"][0]["fields"]["id"] = "text"
    with pytest.raises(ValueError, match="key must be a declared nonempty_text field"):
        FeedbackContract.model_validate(action_payload)
    action_payload["sources"][0]["fields"]["id"] = "nonempty_text"
    rule = action.pop("rule")
    with pytest.raises(ValueError, match="exactly when it has a rule"):
        FeedbackContract.model_validate(action_payload)
    action["rule"] = rule
    calls = action["calls"]
    action["calls"] = [*calls, {**calls[0], "fixed": {"comment_public": True}}]
    with pytest.raises(ValueError, match="call tool only once"):
        FeedbackContract.model_validate(action_payload)
    action["calls"] = calls
    action_payload["actions"] = [action, action]
    with pytest.raises(ValueError, match="duplicate feedback action"):
        FeedbackContract.model_validate(action_payload)


def test_action_validates_tool_roles_visibility_and_argument_names(action_payload):
    action = action_payload["actions"][0]
    allowed = {"zendesk_get_tickets", "google_sheets_get_many_rows", "zendesk_update_ticket"}
    with pytest.raises(ValueError, match="zendesk_update_ticket is not visible"):
        validate_feedback_tools(
            FeedbackContract.model_validate(action_payload), allowed - {"zendesk_update_ticket"}
        )
    action["trigger_tools"] = ["zendesk_get_ticket"]
    with pytest.raises(ValueError, match="zendesk_get_ticket is not visible"):
        validate_feedback_tools(FeedbackContract.model_validate(action_payload), allowed)
    action["trigger_tools"] = ["zendesk_find_or_create_organization"]
    with pytest.raises(ValueError, match="cannot be used for this feedback role"):
        validate_feedback_tools(FeedbackContract.model_validate(action_payload))
    action["trigger_tools"] = ["zendesk_get_tickets"]
    call = action["calls"][0]
    call["arguments"] = {"organization_id": "id"}
    with pytest.raises(ValueError, match="omits required feedback action arguments"):
        validate_feedback_tools(FeedbackContract.model_validate(action_payload), allowed)
    call["arguments"] = {"misspelled_argument": "id"}
    with pytest.raises(ValueError, match="unknown feedback action arguments"):
        validate_feedback_tools(FeedbackContract.model_validate(action_payload), allowed)
    call["arguments"] = {"ticket_id": "id"}
    call["collection_argument"] = "unknown_tags_argument"
    with pytest.raises(ValueError, match="unknown feedback action arguments"):
        validate_feedback_tools(FeedbackContract.model_validate(action_payload), allowed)
    call["tool"] = "zendesk_get_ticket"
    with pytest.raises(
        ValueError, match="zendesk_get_ticket cannot be used for this feedback role"
    ):
        validate_feedback_tools(FeedbackContract.model_validate(action_payload))
