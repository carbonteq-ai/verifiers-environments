# Freshdesk duplicate ticket feedback review

The public request names the similarity rules in `ss_merge_rules / ws_rules` and restricts duplicates to tickets from the same requester. A close subject or description match can still belong to a different requester. The agent needs the rule rows and the ticket details before deciding which tickets qualify, which ticket to retain, and which amounts support the summary. A missing requester ID leaves the ticket outside any verified pair.

The draft covers the rule worksheet and its rows, the Freshdesk ticket population, the `ws_log` destination and headers, and the active `#support-merges` destination. It treats `ws_log` as a tab in the named workbook. The rules projection accepts the correct worksheet's complete grid or an unfiltered row search using the explicit public IDs. The separate worksheet identity check covers the row search because its result gives counts and values without resolved spreadsheet and worksheet IDs.

## Synthetic controls

- The ticket-update controls withhold the rules rows while returning worksheet metadata, use the same worksheet ID in a different workbook, and return filtered or truncated rules. The ready control includes one matching-requester pair and two protected tickets with the same subject and amount. The protected tickets have a different requester or an unknown requester.
- The note controls remove and restore the ticket population. The log controls compare the requested worksheet with the same worksheet ID in a different workbook. The Slack controls compare the exact requested channel with a similarly named channel.
- In a synthetic world, the native tools appended a private cross-reference, closed the later ticket in the matching-requester pair, appended one log entry, and sent the summary with the source amount. The snapshots retain all ticket IDs and show equal field values for both protected tickets. An isolated negative check confirms that the native update tool still accepts a close of a different requester's ticket, so the protected requester condition needs qualification at the effect level.

## Qualification limits

The available Freshdesk operations perform single-ticket updates and append notes. A cross-reference and a closure verify the synthetic duplicate disposition. Native merge qualification requires a merge action or relationship to observe. The source checks leave comparison thresholds, primary selection, write arguments, committed effect ordering, and message amount accuracy to evaluation. The real rule columns and amounts remain deferred under this public-only review. Empty collections currently leave the corresponding source unobserved, and a truncated canonical rules lookup is marked unavailable. A complete response from either supported rules read resolves truncation where the native tools can return all rows.
