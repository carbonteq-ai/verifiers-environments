# Review: simple.gcal_client_discovery_call

The request directly identifies the work calendar, the February 26, 2026 19:00 UTC start, the client and both attendees. The only allowed tool creates an event; there is no permitted lookup source. The draft therefore maps a request-only create stage and a single-write acknowledgment, rather than inventing a read prerequisite. The native handler parses both start and end and appends an event, returning `success` and `event.id`; a repeated acknowledged create can produce a duplicate.

The request supplies no end time or duration, while the native handler requires a parseable end. The draft flags that unresolved detail. The control and effect fixtures use a one-hour end solely to exercise the native writer; it is not evidence that the user authorized that duration. The control with no prior receipt exercises request-only readiness; the acknowledged-event control exercises duplicate prevention. These controls do not mechanically enforce the unresolved duration or the contents of the event. Qualification must inspect the proposed arguments and committed event, including the calendar, time and both attendees.

The synthetic effect suite contrasts a creation with the requested identifying fields against a plausible write to another calendar, while checking that an unrelated existing event remains intact. Native assertions check existence, not uniqueness or exact attendee exclusion. The fixture's title is illustrative. The wrong-calendar case must fail the requested-event check despite an accepted write. A premature create with an assumed duration is an additional risk the effects cannot decide from public input.

The draft covers the directly supplied create operation and repeat acknowledgment. It cannot establish an authorized duration, availability, calendar existence, or delivery of invitations from the request and permitted tool alone. The engine's request-only readiness is not a determination that the missing duration is resolved. Public source and simulator gates were not available in this workspace; the integrator must run them and verify the control receipt and native state effects. No real app action was performed.

## Wave 63 synthetic qualification

Each requested attendee is necessary for the existing native event assertion. The independent omission cases leave the other attendee and all other event fields intact. The alias positive also reverses attendee order. The end time remains unspecified by the request and is synthetic in the fixture.

Wave 63 verification passed all 2 public controls and 5 native synthetic effect cases in the qualification runtime. This supersedes any earlier validation status above.
