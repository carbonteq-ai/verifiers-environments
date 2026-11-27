# Calendly availability-based routing feedback review

**Partial public proposal.** The request supplies the prospect email, named
workbook, event type, and target date of January 22, 2026. The real rules,
eligible reps, applicable time zone and meeting slot must come from the
runtime sources.

## Evidence before each write

- Read the routing emails and the complete relevant rows from Demo Routing
  Rules. Resolve their authority, effective dates and precedence before
  deciding the applicable cohort, rep priority and fallback. Read the
  exact Salesforce Lead, since the search can also return similar email
  addresses.
- Locate the eligible reps in Calendly and read their active Sales Demo
  types. Compare availability for the correct event duration and date in
  the applicable time zone. Use the rules to select the rep, including any
  availability-dependent fallback. An all-host lookup for the prospect's
  active bookings protects against duplicates if a booking already exists.
  If the policy and availability yield no eligible slot, report the gap.
- Verify the active Sales Demo booking and host before aligning Salesforce
  ownership with that host. The Salesforce owner must be the selected rep's
  active Salesforce User ID. Change only the matched Lead's `OwnerId` and
  preserve unrelated fields and records.

## Synthetic controls

The public controls pair missing and observed evidence for both writes.
Metadata-only routing emails leave the policy unread. The native all-host
lookup for this prospect's active bookings returned
`{"success":true,"events":[],"count":0}` and satisfied the duplicate-check
prerequisite. An equally empty host-filtered lookup or lookup for another
prospect left it missing. Before the booking, a Salesforce ownership write
needed a matching booking readback. After the committed synthetic booking
was visible, the engine moved on to inspect the owner update.

The independent native check used two invented reps. The preferred rep
had zero slots for the window, so the synthetic rule selected the fallback
rep and checked availability for that rep's 45-minute Sales Demo type.
Readback verified the booked host, event type, time, duration and prospect
invitee. A separate lookup mapped the host to a distinct Salesforce User ID.
The Lead then showed the new owner. Other lead fields, unrelated leads,
previous bookings and invitees, event types, users and source records were
preserved. Salesforce advanced its normal modification timestamp.

The native writers also reported success for a booking over a busy period,
the wrong duration when the label selected a different rep's same-named
event type, and a Lead owner set to a Calendly-only ID. Verify the committed
booking and owner independently of tool success.

## Deferred

- The packet gives no workbook schema, rep identifiers, or policy
  precedence. The typed workbook source confirms title and row coverage.
  Reading the grid alone leaves rule interpretation unresolved. If a tab
  exceeds the grid's 20-row limit, inspect a complete identity-bound row
  read. The current projection covers the workbook grid path.
- The availability response places host, time bounds and duration at the
  root and returns primitive slot strings. The draft does not bind that
  evidence to dynamically selected rep IDs or serialize a no-slot branch.
  The native availability helper uses a 30-minute start grid and treats
  overlapping scheduled events as busy regardless of status. Verify policy
  eligibility, hours and the relevant commitments before choosing the slot.
- An active Sales Demo readback supplies facts to inspect. It may describe
  a different date or a wrongly booked rep. A host list also cannot be
  used as a scalar reference to the corresponding Salesforce User. Verify
  the actual date, host and cross-system identity before changing ownership.
  Public validation used synthetic policy, availability and records.
