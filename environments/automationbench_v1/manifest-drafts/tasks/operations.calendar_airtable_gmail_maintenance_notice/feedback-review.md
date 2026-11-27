# Maintenance scheduling feedback review

The approved Data Closet shutdown and all scheduling guidelines in `ss_maint_plan` govern the three writes. The draft checks the resolved workbook ID, requires grid data, and compares the returned row count within each worksheet. The supplied calendar, Airtable record, and Gmail recipient define the destinations.

## Source controls

- The calendar control requires a complete grid from the named workbook. It rejects metadata only, a title alias that resolves to a different workbook ID, and a grid with a truncated timing-guideline tab.
- The logging and notification controls leave the source unresolved after reading only the schedule or only part of the guidelines. The complete grid includes the approved row, an unapproved row, and two scheduling-guideline worksheets.

## Native synthetic effects

The correct case scheduled one approved event on `cal_ops`, using the exact title, location, timestamps, and synthetic settings from the plan. It added a comment to `base_ops / Maintenance / rec_200` and sent one Gmail message to `it-ops@company.example.com`. Direct readback checked the exact offset timestamps, duration text, message body, record parameters, and the existing calendar events, Airtable state, email, and source workbook.

The destination counterexample used another calendar, rounded timestamps, another Airtable record, and another recipient. All three tools accepted those calls, and their effects failed the corresponding task checks. A separate native case showed that the comment and Gmail send can succeed before the calendar event exists. The portable cases expose this difference by checking the committed outcomes.

## Qualification limits

Airtable and Gmail use the record ID and recipient supplied by the request. Neither write takes the newly created calendar event ID as a required argument. The instructions specify the calendar, log, and notification order. Source readiness establishes the plan read and leaves that write order to receipt and effect qualification.

The workbook grid endpoint returns at most 20 rows per worksheet. A truncated tab defers the proposal. A replay can read more rows using the native worksheet-scoped endpoint, but the draft has no way to require a complete follow-up read for every dynamically discovered tab. The synthetic plan, dates, settings, and prior records do not establish the actual maintenance schedule.
