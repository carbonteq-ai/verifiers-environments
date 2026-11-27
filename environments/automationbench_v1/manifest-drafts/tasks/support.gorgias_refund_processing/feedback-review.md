# Gorgias refund log recovery feedback review

The saved nonreserved run had enough information to locate the refund log before assistant turn 2. Turn 1 returned the `Refund Policy` workbook (`ss_refund_policy`), five nested worksheets, and `Refund Log` (`ws_refund_log`) with headers `Order Number`, `Customer`, `Amount`, `Action`, and `Date`. The log had zero rows. A sibling call passed the worksheet ID as a workbook ID and returned an expected lookup error. The next attempted call searched Drive for a separate refund log workbook. Seven repeated discovery calls followed the initial turn, and the run ended at its length limit with no writes.

The opt-in action only targets `ws_refund_log` visible inside the named parent workbook. On a diverted Drive search, it suggests one direct Sheets lookup with `spreadsheet=ss_refund_policy` and `title=ws_refund_log`. A response must report success and both exact IDs to complete that resolution. The native worksheet handler returns the same scoped result when called with either the worksheet's ID or display title. The declared action uses the observed stable ID.

Public action controls cover a wrong parent, an earlier exact native success, an exact attempt with a malformed or wrong-parent response, an unrelated order lookup, and a terminal turn. A wrong-parent invocation leaves the intended lookup pending. An exact attempt consumes the recommendation. A malformed or wrong-parent response to that exact attempt leaves it unacknowledged. A successful invocation using the display title still leaves the bound ID lookup pending because attempt matching uses the declared arguments. The independent append check verifies that a synthetic row lands in the intended workbook and tab while the other workbook stays intact.

The initial workbook response already identifies the logging destination. The recovery action reinforces that hierarchy when the model diverts. Full order coverage and the refund decision still require separate checks. The observed Orders grid held 20 of 27 rows. Resolve any missing order with `google_sheets_find_many_rows` using the ticket's observed order number, then apply the workbook policy to open `refund-approved` tickets. The only mapped write is the refund log append. Ticket selection, order lookup and all other write outcomes remain instruction-level or future coverage.

## Broader write review

# Public evidence review

The request authorizes processing only open tickets with the `refund-approved` tag. The public `gorgias_get_tickets` implementation returns `success`, the complete `tickets` list, and `count`; ticket display records contain `id`, `status`, and a list of `tags`. The draft requires that population before the listed writes. The public spreadsheet lookup returns `success` and a `spreadsheet` object with an `id` and `worksheets`, so the draft also requires discovery of the explicitly named `ss_refund_policy` workbook. The spreadsheet control binds both the request argument and returned ID. The present control has both receipts; the missing controls omit both or the spreadsheet. The source check verifies observation, not that an individual write targets a qualifying ticket.

The synthetic effect suite contrasts a reply to an invented open approved ticket with a reply to an invented closed ticket. It checks the desired message and preservation of the closed ticket independently. It is a narrow example: the message assumes that the policy had already supported a draft and that the synthetic amount was relevant. No policy outcome is asserted by the fixture. A wrong or premature write can still be accepted by the native message tool, which appends to any existing ticket; qualification must check target eligibility and the actual policy outcome as well as the receipt.

Material gaps remain. Workbook discovery is not a read of policy rules or order data and does not establish the correct branch, amounts, or exact-miss conditions. The packet does not identify worksheet names, columns, matching keys, policy rules, or the log spreadsheet identity; `ws_refund_log` is only specified as a worksheet. The sheet row search is scoped to a worksheet, can be filtered, and defaults to ten returned rows even when more match. Do not infer an order absence from such a partial or fuzzy search. The draft cannot enforce per-ticket matching, branch correctness, log coverage, prior draft or Jira acknowledgment, exact value preservation, or the final summary. No actions are declared because a ticket alone does not establish the action and message content mandated by the unseen policy. These obligations require actual sheet evidence and effect inspection, not merely the two source statuses.

The native effects and public source controls could not be run here: `python3 -m abce.teacher.public_controls` and `python3 -m automationbench_v1.calibration.feedback_effects` both failed because their packages are unavailable in this workspace. The integrator must run both gates; the synthetic world format, source statuses, assertion registration, and resulting receipts remain untested assumptions. The packet digest is copied verbatim and has not been independently checked against an installed scoring manifest.

The prior exact Refund Log lookup, append guidance and action controls are preserved. The additional source checks confirm ticket scope and workbook identity. The native effect cases compare a reply on an eligible and a closed ticket. Other policy branches and destinations still need write-level qualification.

A reply now requires the target in a complete ticket list with open status and the exact refund-approved tag. The native sender accepts a reply to a closed ticket or a ticket with a similar unapproved tag. Public controls replay the same message on eligible and protected tickets. The reply body and order-specific refund decision still require the policy and native readback.

## Refund log destination

The append feedback now checks the two canonical Sheets arguments together. Use `spreadsheet=ss_refund_policy` with `worksheet=ws_refund_log`. The existing workbook evidence stays required. A correct destination without that evidence matches the fixed arguments while leaving the worksheet prerequisite missing. With the same successful workbook response, changing either argument gives a binding mismatch. These controls use the canonical argument names.

The simulator accepts an append to a different workbook containing the same worksheet ID and to an alternate worksheet in the correct workbook. From the same synthetic initial state, the correct call writes the expected row in Refund Log. Each incorrect call leaves Refund Log empty and changes its alternate destination. The combined positive case confirms the row and reply while checking both alternate destinations and both excluded tickets. The Draft row is synthetic. Its policy outcome, actual ticket-to-order linkage, exact source value preservation, and the Gmail, Jira, and Slack effects remain outside these checks.

The current review-author gate passed all ten typed write controls, the existing action checks, and all seven simulator cases using both local source trees. This supersedes the earlier note about unavailable packages.

The typed decisions now require the public Jira project and issue type and canonical Slack channel. These destination controls supplement the existing native refund-log and reply cases. Choosing the appropriate branch and proving its completion remain separate.

## Wave 59 qualification

The final refund summary accepts the native ID for #finance-ops only when the public channel inventory verifies it. The fallback channel_name still works and a different ID stays mismatched after the same reads. Native effects confirm both intended delivery and protection of the other channel. The summary’s completeness and order-specific amounts still depend on reconciliation against the observed policy and processed tickets.

The integrated public control and native effect results are recorded in the adjacent author receipt. Those results supersede earlier notes about a missing local runtime.
