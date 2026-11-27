# Review: simple.gcal_quarterly_business_review

The public request authorizes one event with the named title, location, two attendees, and a two-hour interval starting at 15:00 UTC on March 31, 2026. The allowed detailed-event writer accepts these values and returns `success` and `event.id`; its public implementation appends an event. The proposal uses request-only authority, fixed scalar arguments, and a single-write acknowledgment to hold a repeat after a successful creation. The source-present analogue is the request-only positive control; the wrong-start and acknowledged-prior-write controls contrast it. There is no separate source-missing control because no read tool is allowed or required for the supplied event details.

The synthetic effect cases bind checks to the created event ID, compare all requested fields, and check preservation of a pre-existing fixture event. The wrong write starts at 10:00 UTC, five hours early. The attendee list is checked in native effects rather than fixed arguments because the contract's fixed values are scalar. A successful tool response alone does not establish the event's full content or destination.

The request does not name a calendar, and the only allowed tool offers no calendar discovery. The fixture calendar is invented and does not establish a real destination; selection of an appropriate calendar remains unresolved. The native handler accepts a missing calendar ID as an empty string, which is not evidence of a valid or intended calendar. The fixed UTC strings are one valid representation; equivalent offset representations may be rejected by the literal argument checks and require review. The simulator's datetime assertion also compares normalized strings, rather than converting equivalent offsets.

JSON files were generated and inspected against the public schema and native implementation. The public control runner could not be executed here: the `abce` module is unavailable. The integrator must run both source and simulator gates; the synthetic world shape, engine outcomes, and result-bound effects remain untested assumptions. No external service or real calendar was accessed.

## Wave 63 synthetic qualification

The native receipt-scoped location check now contrasts Conference Room A with an otherwise identical event in Conference Room B. The explicit UTC interval takes precedence in the fixture. The inherited literal feedback binding still catches the wrong UTC start. The equivalent -05:00 interval with native aliases hits that same binding, so equivalence evidence remains partial pending a reusable exact-instant comparator. Native timestamp assertions also compare serialized offsets.

The local-offset native fixture creates an event with the requested non-time fields. Its UTC-string assertions fail under the inherited serialized comparison, although -05:00 represents the same requested instants.

Wave 63 verification passed all 4 public controls and 4 native synthetic effect cases. This supersedes any earlier validation status above.
