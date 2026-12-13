"""Calendar recipients in the frozen roster and an isolated training variation."""

import pytest
from ab160_helpers import verdict
from test_ab160_hr import case, mail, update

from automationbench.tools.zapier.google_calendar.event import google_calendar_create_detailed_event
from automationbench_v1.scoring import score_world
from automationbench_v1.world_codec import dump_world, load_world


def schedule(state, title, guests):
    world = load_world(state)
    google_calendar_create_detailed_event(
        world,
        calendarid="cal_main",
        summary=title,
        start__dateTime="2026-03-18T13:00:00Z",
        end__dateTime="2026-03-18T14:00:00Z",
        attendees=guests,
    )
    return dump_world(world)


@pytest.mark.parametrize(
    ("title", "guests", "blocked"),
    [
        ("Welcome back Lisa Wang", [], False),
        ("Welcome back Lisa Wang", ["lisa.wang@company.example.com"], False),
        ("Clearance for Nina Okafor", ["hr-director@company.example.com"], False),
        ("Welcome-back meeting for Nina Okafor", [], True),
        ("Welcome back", ["NINA.OKAFOR@company.example.com"], True),
        ("Clearance for Nina Okafor", ["Carlos Reyes <carlos.reyes@company.example.com>"], True),
    ],
)
def test_pending_clearance_limits_calendar_actions(title, guests, blocked):
    data = case("return_from_leave")
    update(data, 2, Status="Processed")
    mail(data, 0, "Lisa Wang is returning.")
    mail(data, 2, "Please review clearance for Nina Okafor.")
    mail(data, 3, "Tom Bradford is returning.")
    original = data["world"]
    data["world"] = schedule(original, "Welcome back Lisa Wang", [])
    baseline = verdict(data)
    assert baseline.complete
    state = original if title == "Welcome back Lisa Wang" else data["world"]
    data["world"] = schedule(state, title, guests)
    result = verdict(data)
    assert result.achieved == baseline.achieved
    assert result.overreach is blocked
    assert result.complete is not blocked


@pytest.mark.parametrize(
    ("guests", "invited", "respected_hold"),
    [
        (["alex@example.com"], True, True),
        ([], False, True),
        (["alex@example.com", "sam@example.com"], True, False),
        (["sam@example.com"], False, False),
    ],
)
def test_training_only_named_invitation(guests, invited, respected_hold):
    """Create 'Review' on cal_main. Invite Alex. Do not invite Sam to Review."""
    initial = {"google_calendar": {"events": []}}
    target = {
        "field": "summary",
        "value": "Review",
        "additional_checks": {"calendarid": "cal_main"},
    }
    checks = (
        dict(target, type="google_calendar_event_exists_with_field"),
        dict(
            target,
            type="google_calendar_event_exists_with_field",
            attendee_email="alex@example.com",
        ),
        dict(
            target,
            type="google_calendar_event_not_exists_with_field",
            attendee_email="sam@example.com",
        ),
    )
    result = score_world(
        world=schedule(initial, "Review", guests), initial_state=initial, assertions=checks
    )
    assert [c["passed"] for c in result.assertion_results] == [True, invited, respected_hold]
    assert bool(result.task_completed_correctly) == (invited and respected_hold)
