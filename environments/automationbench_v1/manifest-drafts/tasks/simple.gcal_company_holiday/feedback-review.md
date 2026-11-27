# Review: simple.gcal_company_holiday

The request authorizes one event and supplies the calendar ID, title and date. The only allowed tool is the detailed-event writer; no external source read is needed or available. The draft therefore uses a request-only stage, fixes the explicit destination, title and all-day flag, and guards against a repeat after a successful receipt. The instruction also specifies a one-day interval. The fixed-argument checks do not enforce the date interval; qualification must inspect it independently.

The public writer parses the supplied start and end as ISO datetimes, stores `all_day`, appends an event, and returns `success` plus `event.id`. Its displayed event does not include `all_day`, so an acknowledgment alone cannot establish that property. The source-present analogue is the request-only ready control; the wrong-calendar control should report a mismatch, and acknowledged and unconfirmed earlier attempts should hold a repeat. There is no source-missing control because this stage has no read prerequisite. The synthetic effect suite contrasts the requested event with writes to another calendar and with the all-day flag omitted, while checking an invented existing event remains intact.

The date-only user request does not specify a time zone. The fixture uses naive midnight-to-midnight values, and the assertion normalizes them as UTC; this is a synthetic convention, not evidence of the actual work calendar's zone. The writer does not validate calendar existence or permissions. The single-write rule recognizes the public success/ID receipt, but it cannot confirm all event properties from that receipt. Date accuracy, unintended recurrence or other extraneous arguments, and actual committed state remain effect-review obligations.

Local execution of the public controls was attempted with `python3 -m abce.teacher.public_controls`, but the `abce` package is not installed in this environment. The source and simulator gates, assertion envelope and synthetic world compatibility remain untested and must be checked by the integrator. No real calendar action was taken.

## Wave 63 synthetic qualification

A one-day all-day event at the requested date and a two-day all-day event differ only at the exclusive end. A separate shifted-day case checks the exact date. The same midnight boundaries with explicit UTC also qualify. The fixture evaluates persisted all-day fields; display behavior across timezones remains partial.

Wave 63 verification passed all 4 public controls and 6 native synthetic effect cases in the qualification runtime. This supersedes any earlier validation status above.
