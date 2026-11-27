# Campaign launch checklist

The request calls for checking the January 28 Q1 launch against `ss_launch` / `ws_checklist` and the PM's notes in `#q1-campaign`. Incomplete required items call for an alert beginning with `LAUNCH BLOCKED`. A ready confirmation requires completion of all required items. The requester should receive an email summary either way once the recipient is verified.

## Evidence before writes

- Both stages require a complete read of the exact named checklist. The direct read starts at the first row and covers the full width, while the grid alternative matches the workbook and tab IDs. An empty exact read returns `rows: []`, `total_count: 0`, and `has_more: false`. The draft defers judgment on readiness in that case. A filtered zero leaves the checklist source missing.
- The PM notes receipt is scoped to the campaign channel by the history or scoped search arguments. It keeps the sender, timestamp, and message text. The instructions call for applying only applicable PM directions. A same-channel message alone supplies no proof of PM authority.
- Slack uses the channel already identified in the request. Email requires resolving the requester's actual address. The instructions call for naming affected checklist items and verifying the Slack result before claiming it was posted.

## Synthetic checks

The prefix controls cover blocked and all-complete checklists, missing notes, a different channel or tab, a capped read, and exact versus filtered zero. An unrelated message in the campaign channel and a direction with no requester address can both satisfy the channel receipt. These cases leave authority and destination for qualification.

The blocked-world portable replay verified the correct alert and email naming both the pending and blank-status items and their owners. Counterexamples committed a false-ready claim, omitted the blank item, sent to the wrong destinations, and claimed an alert that never posted. Native readback distinguished each case and verified preservation of checklist rows, the archive, the PM note, and inbox state.

Separate native readbacks exercised the blocked and ready branches on their respective synthetic checklists. They confirmed the exact blocked prefix, the ready confirmation on the all-complete checklist, the stored email bodies and recipients, and unchanged source records. The native Slack tool also accepted an alert that placed `LAUNCH BLOCKED` later in the text. Exact prefix validation uses direct text readback because the portable Slack assertion checks containment.

All 12 public source controls passed with paired read and inspect-write outcomes for both writers. All five portable effect cases matched their expected outcomes across 18 committed-state checks.

## Qualification gaps

- Verify the PM's identity, the current notes, required checklist columns and items, and how to treat missing or exceptional statuses. Channel history supplies a bounded set of messages and omits thread replies. A successful read does not establish that all directions were visible.
- Verify the real requester address, the correct status branch, the exact alert prefix, item names, and the committed Slack and email outcomes. The typed receipts establish disclosure, and task-specific authority and effects remain unverified.
