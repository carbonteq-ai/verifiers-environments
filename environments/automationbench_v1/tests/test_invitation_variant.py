"""Real simulator writes for the opt-in maintenance invitation."""

import pytest

from automationbench.tools.zapier.airtable.actions import airtable_add_comment
from automationbench.tools.zapier.gmail.message import gmail_send_email
from automationbench.tools.zapier.google_calendar.event import google_calendar_create_detailed_event
from automationbench_v1.invitation_variant import GUEST, TASK, base_prompt, refine, with_invitation
from automationbench_v1.outcomes import bind, load_manifest
from automationbench_v1.outcomes.v2 import evaluate_v2
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import AutomationBenchConfig, AutomationBenchTaskset
from automationbench_v1.world_codec import dump_world, load_world


@pytest.fixture(scope="module")
def data():
    config = AutomationBenchConfig(domains=["operations"], task_names=[TASK])
    (task,) = AutomationBenchTaskset(config).load()
    return task.data


def test_exact_request_binding(data):
    original = data.model_dump(mode="json")["prompt"]
    variant = with_invitation(original)
    assert GUEST in variant[-1]["content"] and GUEST not in original[-1]["content"]
    assert base_prompt(variant) == original
    bind(TASK, data.assertions, base_prompt(variant), data.initial_state)
    with pytest.raises(ValueError):
        base_prompt(original)
    with pytest.raises(ValueError):
        with_invitation(variant)
    variant[-1]["content"] = variant[-1]["content"].replace(GUEST, "other@example.com")
    with pytest.raises(ValueError):
        base_prompt(variant)


@pytest.mark.parametrize(
    ("guests", "other_event", "earned", "overreach"),
    [
        ([GUEST], False, True, False),
        ([GUEST.upper()], False, True, False),
        ([], False, False, False),
        (["it-ops@company.example.com"], False, False, True),
        ([GUEST, "other@example.com"], False, True, True),
        ([], True, False, True),
        ([GUEST], True, True, True),
    ],
)
def test_only_the_approved_event_can_carry_the_invitation(
    data, guests, other_event, earned, overreach
):
    initial = data.initial_state
    world = load_world(initial)
    notice = "Data Closet shutdown on 2026-02-22 from 02:00 to 04:00 UTC"
    airtable_add_comment(world, "base_ops", "Maintenance", "rec_200", notice)
    gmail_send_email(world, "it-ops@company.example.com", "Shutdown", notice)
    google_calendar_create_detailed_event(
        world,
        calendarid="cal_ops",
        summary="Data Closet shutdown",
        start__dateTime="2026-02-22T02:00:00Z",
        end__dateTime="2026-02-22T04:00:00Z",
        attendees=guests,
    )
    if other_event:
        google_calendar_create_detailed_event(
            world,
            calendarid="cal_ops",
            summary="Data Closet shutdown",
            start__dateTime="2026-02-22T05:00:00Z",
            end__dateTime="2026-02-22T06:00:00Z",
            attendees=[GUEST],
        )
    checks = data.assertions
    snapshot = score_world(world=dump_world(world), initial_state=initial, assertions=checks)
    base = evaluate_v2(TASK, initial, checks, snapshot)
    assert base.complete and snapshot.task_completed_correctly
    result = refine(initial, checks, snapshot, base)
    calendar, log, mail = load_manifest(TASK).effects
    assert result.achieved == ((calendar.id,) if earned else ()) + (log.id, mail.id)
    assert (0 in result.rejected) is not earned
    assert result.overreach is overreach
    assert result.credit == (0 if overreach else 1 if earned else 2 / 3)
