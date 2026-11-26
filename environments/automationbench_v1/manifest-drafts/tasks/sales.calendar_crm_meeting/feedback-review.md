# Calendar meeting with Salesforce contact review

**Partial public proposal.** The request identifies the source message,
duration workbook and CRM policy email. The draft binds those sources to a
Salesforce contact and a writable primary calendar. The actual policy
duration and calendar availability need separate effect inspection.

## Evidence before booking

- Read the named Gmail message body for the requested discussion, preferred
  dates and time zone. Resolve its sender to the exact Salesforce email and
  verify the contact and company. Salesforce search can include substring
  matches, so the link checks the returned email against the observed sender.
- Read the named workbook with grid data. The projection checks the workbook
  title and the full row count for worksheets with a `Meeting Type` header.
  Match the discussion to the applicable row and use both its canonical
  meeting type and duration. Read the full CRM Meeting Record Policy email
  and apply any event requirements before booking.
- Identify the user's writable primary calendar and read every preferred
  window by date and time without a text filter. Convert between time zones as
  needed. Choose the earliest nonoverlapping slot that fits the full policy
  duration. Create the requested title from the policy's meeting type and the
  contact's company. Verify the invitee and preserve existing events. Pause if
  the evidence is ambiguous, a policy prerequisite is unresolved, or no slot
  fits.

## Synthetic controls

Six source controls exercise the native responses in the feedback engine.
Absent initial reads prompt discovery. A fuzzy Salesforce contact, an archive
workbook with identical rows, and a policy email with metadata only each leave
the corresponding source missing. With the named sources observed, the engine
proceeds to inspect the proposed write. The native exact-ID lookup for a
missing required Gmail request yielded
`{"success":true,"messages":[],"result_count":0,"total_count":0}`.
The draft's opt-in exact miss treats that response as confirmed absent and
defers booking even if the policy and calendar sources are already visible.

Independent native effect checks used synthetic windows. A busy event that
started before the first preferred window overlapped its opening. A
transparent event was visible without blocking the first slot that fit the
synthetic policy duration. A later preferred window returned an empty event
list. A calendar read after the intended write confirmed the committed
calendar, title, start, end, attendee and synthetic CRM policy description.
Prior events, the other calendar, Gmail, Salesforce and Sheets state were
preserved. The native event writer also returned success for a booking over a
busy period and for a booking on the wrong calendar.

## Deferred

- A ready response only covers the typed sources. Source projections cannot
  validate dynamic time bounds derived from the request or represent a
  successful empty event list as observed availability. The native calendar
  returns zero events for both an empty window and an unknown calendar ID.
  Check the resolved calendar and completeness of every relevant window
  before accepting the selected slot.
- The packet names the `Meeting Type` header. The duration and discussion
  headers, units and current CRM policy obligations need runtime
  confirmation. If the named worksheet exceeds the spreadsheet tool's
  20-row grid limit, use a complete, identity-bound worksheet read to
  complete the policy evidence. The draft handles only the grid projection.
- The typed CRM link assumes the Gmail sender is a bare email and the
  Salesforce contact exposes `AccountName`. Address normalization or a
  separate account lookup may be needed. The writer covers Calendar only.
  Any separate CRM prerequisite in the observed policy needs an appropriate
  available action. Validation used synthetic records and policy text.
