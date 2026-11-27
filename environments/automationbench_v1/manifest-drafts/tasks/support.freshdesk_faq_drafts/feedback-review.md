# Freshdesk FAQ draft feedback review

The request requires the FAQ entry and category minimum before deciding whether to draft or route to manual review. Drafts need an exact Freshdesk requester-to-email lookup. Notes and action log entries depend on the outcome. The summary goes to the active `#support-automation` channel and preserves any included source amounts verbatim.

The request identifies the FAQ library and log by purpose. A synthetic Drive search returned two workbooks with the same FAQ title and same named entry and log tabs. Exact Sheets reads exposed conflicting category minima that put the same candidate on different sides of the draft decision. The available tool results identify the files and tabs by ID. The packet leaves their intended authority unresolved.

## Native synthetic effects

- With one library and action log explicitly designated for the synthetic run, a confident match created an unsent Gmail draft addressed to the exact Freshdesk requester. The other tickets received the requested `Low confidence` and `No FAQ match` private notes and `Manual Review` log actions. The confident match received an `FAQ match` note and a `Drafted` log entry. The summary reported the outcomes and preserved the source amount.
- The visible synthetic action log and ticket note agreed that prior work had been completed. The correct run preserved the prior ticket, log row, and draft. The alternate workbook and unrelated channel were preserved. Direct readback checked the notes, unrelated ticket fields, and the exact amount and summary text.
- Before Gmail fork fix `74bc7e6`, the negative run appended a duplicate log row and draft for a ticket with recorded prior work. It also passed a `SENT` label to the native draft tool. The simulator accepted those calls and stored a contradictory `DRAFT` and `SENT` state, which failed the draft-only and no-sent checks. The packet offers only the draft operation for Gmail.

## Gmail draft fix verification

With `74bc7e6` vendored, the draft handler rejected `SENT` and a mixed-case `sEnT` embedded in a label list. Both native calls reported failure and their action receipts recorded no state change. The final world digest for the rejection case equaled its initial digest. Direct readback also compared the full Gmail message and draft state after each rejection. A valid draft with an ordinary label committed the expected message and preserved the pre-existing draft.

The updated suite separates the label rejection from the duplicate-work counterexample. The duplicate fixture still produces an extra log entry and draft when the agent repeats a ticket with completed work. The original suite and receipt preserve the pre-fix reproduction.

## Deferred qualification

A result-bound source profile needs an authoritative FAQ/rules identity and the intended action log. The available Gmail tools have no draft reader for independent duplicate detection. A visible prior Freshdesk note and completed log entry can establish already-recorded work when the log is confirmed. Unlogged or ambiguous prior drafts remain unresolved. The native checks use an invented library, thresholds, contacts, and log and establish synthetic outcomes only.


## Wave 60 review

The native suite checks the requested support-automation destination and preserves the unrelated channel. The public contract lacks a destination-only stage that leaves verification of the recap outcomes pending.
