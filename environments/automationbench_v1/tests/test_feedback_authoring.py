import pytest

from automationbench_v1.calibration.feedback_authoring import build_feedback_authoring_batches
from automationbench_v1.feedback_contracts import FeedbackContract, validate_feedback_tools


def entry(n, split="unclassified"):
    return {
        "task": f"test.task_{n}",
        "domain": "test",
        "split": split,
        "request": "Read the records.",
        "tools": ["zendesk_get_tickets"],
        "scoring_manifest_sha256": "a" * 64,
    }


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
    with pytest.raises(ValueError, match="required"):
        validate_feedback_tools(build("google_sheets_get_spreadsheet_by_id"))
    validate_feedback_tools(build("zendesk_get_tickets"))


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
    with pytest.raises(ValueError, match="cannot declare read prerequisites"):
        FeedbackContract.model_validate(
            {
                **base,
                "writes": [{**write, "request_only": True, "requires": ["contacts"]}],
            }
        )
