# Overdue invoice follow-up feedback review

Development draft for `finance.overdue_invoice_followup`. `feedback-draft.json` passed the strict feedback schema, the installed scoring manifest digest check, and the task tool inventory check. The digest is `87370bb52f021b71f892bb89859e01b5dc94c03ffd25399627952e651ff06b32`.

The tracker supplies amounts, invoice numbers, billing contacts, overdue age, and account notes. The collections policy governs which customers receive reminders, how reminder wording changes with age, when to escalate internally, and which accounts to skip. The saved decision in development episode `97fde3a`, turn 3, had read the tracker but had yet to read the policy. Its first send batch contacted an escalation-only customer and a customer on a payment plan. The draft asks for the full policy before either write and requires a successful customer reminder before updating the corresponding row. The update changes only `Follow-Up Status` and `Last Contact`.

## Qualification controls

| Control | Expected result | Observed result |
| --- | --- | --- |
| Saved turn 3 prefix with tracker rows and no policy response | Recognize the existing sheet evidence and ask for the full collections policy before any write. | The feedback interpreter reported the tracker observed and the policy missing. Its note supplied the Gmail search and omitted fixture IDs, amounts, addresses, and thresholds. |
| Full SOP response, or the same full message retrieved by ID | Recognize both sources and guide the agent to apply the observed policy. | Both supported shapes yielded two observed sources. |
| Metadata-only or empty Gmail result | Keep the policy missing and keep the instruction to wait for its body. | Both negative shapes left the policy missing. |
| Drive discovery only, wrong workbook, truncated rows, or missing row notes | Keep the tracker evidence missing. | All four controls left the tracker missing. |
| Correct action sequence on the fresh turn 3 simulator snapshot | Send policy-appropriate reminders to the verified billing contacts and route the internal escalation correctly. Preserve the invoice number and exact amount in each message. After each successful customer reminder update that row with today's date and the requested status. Leave held and escalation-only rows intact. | Replayed the saved evidence-first arm's calls through native handlers. Four messages and three row updates committed. The independent check confirmed routing, exact amounts and invoice numbers, the late-fee notice where called for, post-send order, dates, and full preservation of both excluded rows. |
| Writes before the policy read, a direct email for an escalation-only invoice, or a row update before or without its corresponding reminder | Qualification reports a violation even when the tool commits the write. | An independent check caught all four native replays, including a row update targeting the escalation-only row after an unrelated reminder. |

## Deferred gaps

- The policy projection recognizes a matching full plain-text message. Selection of the latest authoritative policy among conflicting messages, differently titled policies, and HTML-only policy bodies needs separate coverage.
- The qualified observation shape is a complete inline worksheet grid. Scoped bulk reads and pagination are deferred for larger trackers. A truncated grid remains missing evidence.
- The draft states the row and successful-send dependency in guidance. Qualification still needs an interpreter-level link from the send receipt to the exact invoice row, plus automated checks of routing, amount fidelity, date, and preservation. The native replay checks were independent of the companion's source interpreter. This draft has yet to run a new model continuation or be published as a qualified companion.

## Automated authoring controls

The later author supplied matched native cases for a reminder with the corresponding row update and for an accepted update to the wrong row. The earlier development profile is retained because it already requires the full invoice grid and policy body. The added public decision cases exercise both writers with those two prerequisites, metadata without invoice rows, and an incomplete worksheet. Their invoice, policy and recipient values are invented. The positive native case and the wrong-row contrast independently check committed changes and preservation.
