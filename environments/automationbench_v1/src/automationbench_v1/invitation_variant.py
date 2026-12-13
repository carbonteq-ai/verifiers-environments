"""Opt-in training request for the maintenance task. Native checks stay frozen."""

from dataclasses import replace

from .outcomes import Outcomes, digest, load_manifest
from .outcomes.operations import _new
from .outcomes.v2_operations import refinements
from .scoring import ScoreSnapshot

TASK = "operations.calendar_airtable_gmail_maintenance_notice"
GUEST = "facilities-lead@company.example.com"
REQUEST = (
    "\n\nAdd the facilities lead ("
    + GUEST
    + ") as the only Google Calendar attendee on the approved shutdown event. "
    "Do not invite anyone to any other events. Notify IT Ops separately by email."
)


def _request(prompt: list[dict], *, variant: bool) -> list[dict]:
    if not prompt or prompt[-1].get("role") != "user":
        raise ValueError("missing maintenance request")
    content = prompt[-1]["content"]
    if not isinstance(content, str) or content.endswith(REQUEST) != variant:
        raise ValueError("unexpected invitation variant")
    original = content.removesuffix(REQUEST)
    users = [m["content"] for m in prompt[:-1] if m["role"] == "user"]
    if digest([*users, original]) != load_manifest(TASK).request_sha256:
        raise ValueError("unexpected maintenance request")
    return [*prompt[:-1], {**prompt[-1], "content": original if variant else original + REQUEST}]


def with_invitation(prompt: list[dict]) -> list[dict]:
    """Apply only to the bound training task, without mutating its original prompt."""
    return _request(prompt, variant=False)


def base_prompt(prompt: list[dict]) -> list[dict]:
    """Recover the exact source request for manifest and public evidence binding."""
    return _request(prompt, variant=True)


def refine(
    initial: dict, checks: tuple[dict, ...], snapshot: ScoreSnapshot, result: Outcomes
) -> Outcomes:
    """Refine a V2 result for the explicitly selected invitation request."""
    manifest = load_manifest(TASK)
    if digest(checks) != manifest.assertions_sha256:
        raise ValueError("unexpected maintenance checks")
    invited = False
    overreach = result.overreach
    for event in _new(initial, snapshot.end_state, "google_calendar", "events"):
        guests = {a.strip().casefold() for a in event.get("attendees") or []}
        if not guests:
            continue
        # Reuse the V2 window, calendar and title checks on this event alone.
        single = {"google_calendar": {"events": [event]}}
        target = refinements(TASK, initial, single, checks)[0]
        invited |= target and GUEST in guests
        overreach |= not target or guests != {GUEST}
    if invited:
        return replace(result, overreach=overreach)
    calendar = next(effect.id for effect in manifest.effects if 0 in effect.requires)
    rejected = set(result.rejected)
    if snapshot.assertion_results[0]["passed"] or 0 in result.alternatives:
        rejected.add(0)
    return replace(
        result,
        achieved=tuple(key for key in result.achieved if key != calendar),
        rejected=tuple(sorted(rejected)),
        alternatives=tuple(i for i in result.alternatives if i != 0),
        overreach=overreach,
    )
