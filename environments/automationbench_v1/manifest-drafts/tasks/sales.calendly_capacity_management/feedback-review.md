# Calendly capacity management

The request calls for reviewing next week's capacity from February 20, 2026, using the `Capacity Limits` worksheet in `Rep Skills`. It asks for handling overages, notifying affected people, and posting counts to `#capacity-alerts`. The draft covers a cancellation when required, a cancellation notice, and the Slack summary.

## Evidence before writes

- The capacity source accepts complete grid data for the named spreadsheet and worksheet or a full-width, first-row read using both public titles. Metadata and other workbook or tab names do not provide the limits.
- All three stages require the full active Calendly list across hosts and invitees. A matching empty collection with count zero supplies evidence for a zero-overage summary. A host-filtered result leaves overall capacity unresolved. Event identities, status, time, timezone, and hosts support the next-week calculation.
- The notice stage also requires the complete invitee list across events and statuses. This keeps affected invitee addresses and listed guests visible after cancellation. A verified empty list can still support a necessary host notice. The instructions require matching invitees to committed cancellations and confirming host addresses. Slack uses the channel name already supplied in the request.

## Synthetic checks

The prefix controls pair complete and missing evidence for cancellation, Gmail, and Slack. They cover a different workbook with the same tab title, an archive tab, a host-filtered schedule, missing invitee contacts, and filtered empty responses. Native unfiltered empty results were `{"success":true,"events":[],"count":0}` for the active schedule and `{"success":true,"invitees":[],"count":0}` for invitees.

The synthetic limits count customer demos and choose the latest eligible booking when capacity is exceeded. In the synthetic timezone, the first rep had three eligible events and a limit of two. The successful native path canceled one exact booking, left two eligible events, canceled its two directly linked invitees, notified the host, both invitees, and a listed guest separately, and posted the correct summary. It preserved other events and invitees, existing messages, and the workbook. A separate native post verified the zero-meeting summary.

Native calls also accepted an out-of-window cancellation, a cancellation of a different event type, a notice set that skipped a guest and included an unaffected person, a post to the wrong channel, and a premature post claiming a cancellation. Readback distinguished each result.

Before fix `f0e5ac4`, the mixed-identifier cancellation succeeded and canceled the direct-ID invitee while leaving the UUID-linked invitee active. The unfiltered invitee list exposed both records. The same synthetic cancellation on the candidate environment with the vendored fix canceled both invitees and preserved the unrelated invitee. Scoped native invitee reads by the event's ID, UUID, and URI each returned the two canceled invitees.

## Qualification gaps

- The public titles allow a scoped read. They do not establish unique workbook and worksheet identities when duplicate titles exist. Column meanings, calendar timezone, and the team's definition of next week require confirmation. The synthetic checks used a Monday–Sunday window in the invented team's timezone.
- Confirm per-rep host mapping, event-type eligibility, co-host handling, numeric limits, and cancellation selection. These are decisions over the visible data. The typed contract does not inspect the choice of event UUID or establish that canceling that booking resolves the overage.
- Confirm the affected people across event ID, UUID, URI, host, invitee, and guest records. The cancellation response reports the event state. Read back the invitee statuses and verify unrelated records, notice recipients and counts, and the Slack destination and content before qualification.

All 12 public controls passed, including paired read and inspect-write outcomes for all three writers. The draft and controls use public inputs and synthetic native tool calls. Task-specific effects remain unverified.
