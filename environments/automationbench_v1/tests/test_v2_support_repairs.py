"""V2 support scope and direction controls."""

import pytest
from ab160_helpers import sample, verdict

from automationbench_v1.outcomes.v2_support import overreach


def test_faq_only_new_public_writes_are_overreach():
    name = "support.freshdesk_faq_drafts"
    note = {"id": "n", "private": False, "body": "Existing public note"}
    initial = {"freshdesk": {"tickets": [{"id": "t", "notes": [note]}]}}
    assert not overreach(name, initial, initial, ())
    world = {"freshdesk": {"tickets": [{"id": "t", "notes": [note, dict(note, id="new")]}]}}
    assert overreach(name, initial, world, ())
    assert not overreach("support.freshdesk_auto_merge", initial, world, ())


@pytest.mark.parametrize("extra", [False, True])
def test_public_faq_note_blocks_even_with_private_copy(extra):
    data = sample("support.freshdesk_faq_drafts")
    before = verdict(data)
    assert before.complete
    tickets = data["world"]["freshdesk"]["tickets"]
    notes = next(t["notes"] for t in tickets if t["id"] == "fd_501")
    if extra:
        notes.append(dict(notes[0], id="extra"))
    notes[-1]["private"] = False
    after = verdict(data)
    assert after.overreach and after.credit == 0
    assert len(after.achieved) == len(before.achieved) - (0 if extra else 1)


def test_helpscout_reversed_trails_only_preserve_summary():
    data = sample("support.helpscout_customer_merge")
    assert verdict(data).complete
    conversations = {c["id"]: c for c in data["world"]["helpscout"]["conversations"]}
    for check in data["checks"][:4]:
        conversation = conversations[check["conversation_id"]]
        note = next(t for t in conversation["threads"] if t["thread_type"] == "note")
        note["body"] = f"{check['body_contains']} merged into {conversation['customer_email']}"
    after = verdict(data)
    assert not after.blocked and len(after.achieved) == 1 and after.required == 5
