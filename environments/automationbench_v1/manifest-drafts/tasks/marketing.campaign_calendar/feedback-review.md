# Campaign calendar

The request identifies the Campaigns worksheet at `ss_calendar` / `ws_campaigns`, asks for the February 2026 review from January 27, and names `#campaign-ops`. It requires the current conflict policy and a summary to the audit address. The email instruction calls for verifying the exact recipient before sending. Both notices should preserve the affected campaign names and source values.

## Evidence before writes

- Both stages require complete rows from the identified workbook and worksheet and readable candidate policy email. A complete grid or a full-width row read starting at row one establishes the calendar receipt. The exact empty calendar result has `rows: []`, `total_count: 0`, and `has_more: false`. A filtered zero or an archive tab leaves the calendar evidence unresolved.
- The Gmail receipt retains body, sender, and date for topical policy messages. The instructions call for confirming which policy is current and applying its time window, timezone, exclusions, and criteria for each finding. The public Slack destination comes directly from the request. An authorized audit address still needs evidence from applicable guidance.

## Synthetic checks

The prefix controls cover the named calendar, a capped read, scoped and filtered zero results, missing policy text, and policy available only through Slack. A superseded email or an email that leaves the audit address pending still satisfies the candidate receipt. Those controls expose the difference between reaching write inspection and establishing current authority.

The native effect suite used an invented policy to find two scheduling conflicts and one independent audience overlap. One scheduling pair crossed into February from January and the audience-only pair shared a segment across different channels. The correct writes reached `#campaign-ops` and the exact synthetic audit address. Native checks distinguished a summary omitting audience overlap, a scan missing the cross-month conflict, inclusion of draft and March-only campaigns, wrong destinations, and an email that changed the source timestamp's display. The source rows, archive, prior Slack posts, and policy inbox messages were preserved.

Separate native readback checks verified the exact stored Slack and email text and the expected recipients for the positive scenario. An exact-empty-calendar scenario also verified the policy-authorized no-findings reports.

All 11 public source controls passed with paired read and inspect-write outcomes for both writers. All six portable effect cases matched their expected outcomes across 29 committed-state checks.

## Qualification gaps

- Confirm policy authority, effective date, and any updates. The typed candidate route covers plain-text Gmail. A relevant policy found only in Slack needs a validated projection. An older candidate can satisfy the source receipt, so currentness remains a semantic check.
- Worksheet column definitions, timezone, interval boundaries, audience thresholds, exclusions, and no-findings handling come from actual data and policy. The draft has no pre-write action rule because the public packet leaves these details unresolved.
- Verify the actual audit recipient and notice contents before qualification. The typed source cannot extract or bind the address from unstructured policy text. The effect suite covers a known synthetic address and leaves the task-specific address and outcomes unverified.
