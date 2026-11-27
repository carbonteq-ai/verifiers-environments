The request requires reading the product review meeting email before creating the event. The native Gmail search returns full message bodies, labels, and total_count; the calendar writer accepts explicit calendar, title, times, location and attendees. The positive synthetic prefix contains an inbox email with full timing; the missing prefix has no read. The wrong-calendar control and wrong-time native effect distinguish a plausible incorrect write from the requested outcome, while the existing event is checked for preservation.

The source uses a topical inbox search, with a counted population, and requires a plain-text body. It is a conservative supported stage: a search match alone does not establish that a message is a meeting request or that its details are unambiguous. The instruction requires human or model inspection of that content. HTML-only messages, alternate searches, multiple plausible requests, a truncated population, and messages whose wording does not match the topical query can require additional investigation; this draft does not resolve those cases automatically. The engine does not extract or compare dates, timezone, location, or attendees from prose; qualification must inspect those values and the committed event independently. A wrong time can pass source readiness, which the effect counterexample illustrates. No calendar or email action was performed.

The synthetic cases and their assumptions require independent source and simulator gates. The public bundle is source code; no actual task inbox or scoring outcomes were available for inspection.

Local review: all three JSON files parsed with `python3 -m json.tool`. The public controls runner could not start because the `abce` package is not installed in this workspace, so source status, fixed-argument decisions, simulator state loading, and effect assertions remain untested assumptions for the integrator's gates.

## Wave 63 synthetic qualification

The native effects now read the synthetic inbox request and distinguish read-only progress from event creation. A correct time at the wrong room also fails the composed event check. The new one-write acknowledgment rule distinguishes a prior successful event ID from a success-shaped response missing its ID. A receipt shows occurrence, while the interpreted email details still need verification.

Wave 63 verification passed all 5 public controls and 4 native synthetic effect cases in the qualification runtime. This supersedes any earlier validation status above.

Integration review retained the native repeat cases. Verify prior outcomes against the exact intended target and effect before retrying. The public rule does not treat an unrelated acknowledgement from the same tool as a duplicate.
