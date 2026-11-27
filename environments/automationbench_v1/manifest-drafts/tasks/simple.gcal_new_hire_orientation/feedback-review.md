# Review: simple.gcal_new_hire_orientation

The request authorizes one event titled New Hire Orientation, starting March 3, 2026 at 14:00 UTC and ending at 17:00 UTC, with the three named attendees. The request itself is the source for these details, so the positive control needs no prior read. The fixed-argument check covers title and UTC timestamps, and the instruction covers attendees. A wrong end time is a material error even if the native tool accepts the write. The effect suite contrasts that one-hour event with the requested three-hour event and checks the created event's fields through its returned ID, as well as preservation of an unrelated existing event.

Public native code for `google_calendar_create_detailed_event` parses the supplied ISO timestamps, appends a CalendarEvent, and returns `success` and `event`; its display representation supplies the event ID. An acknowledged earlier creation should hold a repeat, while an attempt without a qualifying acknowledgment is uncertain. Synthetic controls exercise both, along with the ready and wrong-time cases. No source-missing control applies to this request-only stage. The allowed tool list has no calendar discovery or event read tool.

The calendar destination is not specified by the request. The example uses invented `primary` as a fixture assumption, not an established destination or a fixed argument. The tool accepts a missing calendar ID as an empty string, so its default does not establish a primary calendar. The companion cannot resolve which calendar is intended from the permitted tools. Attendee membership and any extra attendee are not enforced by the fixed-argument mechanism; the instruction and native effect checks require independent inspection. Fixed timestamp strings also reject equivalent offset encodings; the explicit UTC form is the public request's equivalent and the preferred checked form.

JSON syntax was checked locally. The public control runner could not run because the `abce` package is unavailable in this workspace; no source or simulator gate has been independently passed here. In particular, control outcomes, result-bound native checks, fixture world loading, and duplicate detection remain untested assumptions for the integrator to verify.

## Wave 63 synthetic qualification

The native receipt-scoped attendee check now contrasts an otherwise identical orientation missing the second new hire with the complete invite. The event duration still has a native UTC fixture. The inherited literal feedback binding still catches the wrong end time. The equivalent -05:00 interval with native aliases hits that same binding, so equivalence evidence remains partial pending a reusable exact-instant comparator. Native timestamp assertions also compare serialized offsets.

The local-offset native fixture creates an event with the requested non-time fields. Its UTC-string assertions fail under the inherited serialized comparison, although -05:00 represents the same requested instants.

Wave 63 verification passed all 6 public controls and 4 native synthetic effect cases. This supersedes any earlier validation status above.
