# Freshdesk multi-queue routing feedback review

Routing depends on the current ticket assignment, the requester-to-tier mapping, and the corresponding queue rule. The draft binds complete reads to `ss_customers / ws_tiers` and `ss_customers / ws_queue_config` by resolved IDs. It also checks the Freshdesk population count and the active `#support-routing` destination. A private note requires the ticket ID from a successful native routing update.

## Source and handoff controls

- Ticket update controls cover missing rules, a capped result, a same-title workbook that resolves to another ID, a verified empty rules table, and the complete exact workbook grid. A complete empty tier list permits inspection for an explicit default rule. Filtered zero and a title alias for a different empty tab leave the tier evidence unresolved.
- Note controls distinguish a missing update, a failed update, an update to a different ticket, and the matching native ticket ID. These checks establish the identity for the note. Inspecting the committed queue and status remains necessary.
- Slack controls reject a similarly named channel when the requested channel is archived. The complete empty-ticket control makes the zero-count summary inspectable.

## Native synthetic effects

Two unassigned synthetic tickets reached their configured queues. One rule explicitly changed the ticket to Pending. The other left its Open status as observed. The committed notes were private, referenced the queue names, and used the ticket IDs from the successful updates. The summary reported exactly two distinct routed tickets. The already-queued ticket, the agent-assigned ticket, the requester without a matching tier, and the source worksheets were preserved.

The counterexample used a stale status, changed a protected ticket, published a note, and overstated the count. State assertions detected the status, protected route, and summary failures. Direct readback also checked the note privacy flag, exact summary text, and protected ticket snapshots. A separate failed update supplied no ticket ID, so the portable dependent note was skipped and the world digest stayed the same.

## Qualification limits

The public packet supplies workbook and tab IDs. The worksheet columns, fallback policy, definition of an unassigned ticket, and required status changes remain dependent on the observed rules and ticket records. Where the tier lookup uses contact details, the draft asks for the exact requester lookup. The generic row projection does not bind that join because the public packet omits the key. Native source and effects controls use invented mappings and do not establish benchmark outcomes.

## Typed write and native readback qualification

The proposed update permits only the ticket ID, destination group, and rule-directed status. The note requires explicit private visibility and retains the successful update's exact ticket ID handoff. The summary binds the requested channel and accepts its observed active ID. The source controls pair accepted payloads with an unrelated priority edit, a public note on the same ticket, and a similarly named channel after a valid channel read.

The native replay adds exact-ticket readbacks for both notes. A matched pair changes only the Gold note visibility and fails its privacy check. A second pair changes only the Slack destination and fails the intended-channel and alternate-channel checks. Queue selection, status requirements, and counting distinct cross-ticket outcomes still depend on interpreting and reconciling the observed source rows. The synthetic ticket IDs and rule values are fixtures.
