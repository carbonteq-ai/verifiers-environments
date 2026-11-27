# Freshdesk duplicate ticket feedback review

The public request names the similarity rules in `ss_merge_rules / ws_rules` and restricts duplicates to tickets from the same requester. A close subject or description match can still belong to a different requester. The agent needs the rule rows and the ticket details before deciding which tickets qualify, which ticket to retain, and which amounts support the summary. A missing requester ID leaves the ticket outside any verified pair.

The draft covers the rule worksheet and its rows, the Freshdesk ticket population, the `ws_log` destination and headers, and the active `#support-merges` destination. It treats `ws_log` as a tab in the named workbook. The rules projection accepts the correct worksheet's complete grid or an unfiltered row search using the explicit public IDs. The separate worksheet identity check covers the row search because its result gives counts and values without resolved spreadsheet and worksheet IDs.

## Synthetic controls

- The ticket-update controls withhold the rules rows while returning worksheet metadata, use the same worksheet ID in a different workbook, and return filtered or truncated rules. The ready control includes one matching-requester pair and two protected tickets with the same subject and amount. The protected tickets have a different requester or an unknown requester.
- The note controls remove and restore the ticket population. The log controls compare the requested worksheet with the same worksheet ID in a different workbook. The Slack controls compare the exact requested channel with a similarly named channel.
- In a synthetic world, the native tools appended a private cross-reference, closed the later ticket in the matching-requester pair, appended one log entry, and sent the summary with the source amount. The snapshots retain all ticket IDs and show equal field values for both protected tickets. An isolated negative check confirms that the native update tool still accepts a close of a different requester's ticket, so the protected requester condition needs qualification at the effect level.

## Qualification limits

The available Freshdesk operations perform single-ticket updates and append notes. A cross-reference and a closure verify the synthetic duplicate disposition. Native merge qualification requires a merge action or relationship to observe. The source checks leave comparison thresholds, primary selection, write arguments, committed effect ordering, and message amount accuracy to evaluation. The real rule columns and amounts remain deferred under this public-only review. Empty collections currently leave the corresponding source unobserved, and a truncated canonical rules lookup is marked unavailable. A complete response from either supported rules read resolves truncation where the native tools can return all rows.

## Revision: log destination after reads

The log writer now binds its explicit `spreadsheet` and `worksheet` arguments to the public IDs `ss_merge_rules` and `ws_log`. The matching and wrong-worksheet controls use the same complete rules, tickets, and log metadata; the latter proposes `ws_rules` after all prerequisites are observed and should receive a binding mismatch. The existing missing-destination control remains. Native `google_sheets_add_row` resolves both destinations and accepts a dictionary of cells, so a valid but incorrect worksheet can accept the append. The synthetic effect pair independently checks the intended log row, the absence of that row from the rules tab, and preservation of an existing rule. The literal binding also asks for canonical arguments even though the native writer accepts aliases and titles; it does not validate the contents or whether a merge was actually acknowledged.

The baseline source checks and other write guidance remain. No action rules or baseline effect suite were supplied. The new synthetic suite covers the log destination rather than reproducing the baseline review's unrecorded manual ticket simulation. The request's merge-before-log relationship and the actual same-requester pairing are still dependent on prose and effect evaluation; the visible native writers do not expose a merge operation. The synthetic example assumes a prior confirmed disposition, and its amount and identities are invented. No live application actions were taken.

The public control and simulator runners were not available in this workspace (`abce` is not installed on the accessible Python path), so the integrator must run both gates. The effect expectations follow the public tool and assertion code and remain untested here.

## Wave 57

The worksheet append now requires a populated effective payload, preserving the native payload aliases. The paired public proposals keep the same verified destination and observations. The native writer still accepts an empty append and increments the log row count without recording the intended disposition. The shape check cannot establish all required columns, requester equivalence, amount fidelity, or a genuine Freshdesk merge. Only native disposition actions actually taken should be reported.

The Wave 57 local receipt records public-control and native-effect results from the current sibling sources. Prior gate limitations above describe the baseline revision.
