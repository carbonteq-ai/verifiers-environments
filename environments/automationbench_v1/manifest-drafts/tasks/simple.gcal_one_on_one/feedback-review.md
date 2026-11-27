# Review: simple.gcal_one_on_one

The request itself supplies the target calendar, title, attendee, and time. February 26, 2026 at 16:00 UTC ends at 16:30 UTC for the requested 30 minutes. The allowed detailed-create tool accepts these fields and appends an event, returning `success` and `event.id`. The draft therefore maps a request-only create stage and a single-write acknowledgment guard. No native read is allowed by the packet, so there is no supported source-present/source-missing pair; the positive request-only control instead starts with no observations. A successful earlier create holds a repeat, and an unconfirmed attempt is treated as uncertain. The acknowledgment is synthetic and its shape follows the public tool code.

The native effect suite contrasts the requested event with a plausible one-hour event. It checks the calendar, title, attendee, start, end, and timed-event flag together, and checks preservation of an invented existing appointment's title. This is not a complete preservation assertion for every property or a count of duplicate events. The create tool does not validate calendar existence or availability, and the packet exposes no read to establish either; neither is inferred as a prerequisite from the request. The stage instruction directs all requested values, but the source-control engine does not independently enforce the attendee or time arguments. The effect suite is intended to catch incorrect committed values, not every alternative serialization of an equivalent instant.

The JSON files parse locally. The public controls and simulator were not run: `python3 -m abce.teacher.public_controls` failed because the `abce` module is unavailable in this environment. The synthetic source-control statuses, world loading, native assertions, and effect outcomes remain unverified assumptions for the integrator's independent gates. No external service or real calendar action was used.

## Wave 63 synthetic qualification

Two identical native writes both persist, and the original existence check still passes. The new overlap check detects that duplicate in a fixture without a prior overlapping Jordan appointment. The same-batch control checks that feedback holds the pair as multiple and can converge on one unchecked proposal. This overlap check is fixture-scoped, and arbitrary duplicates at different times remain partial.

Wave 63 verification passed all 4 public controls and 3 native synthetic effect cases in the qualification runtime. This supersedes any earlier validation status above.
