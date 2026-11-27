import pytest

from automationbench_v1.calibration.feedback_authoring import build_feedback_authoring_batches
from automationbench_v1.feedback_contracts import (
    ExactMiss,
    FeedbackContract,
    Source,
    validate_feedback_tools,
)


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
