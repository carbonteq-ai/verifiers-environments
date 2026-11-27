# Review

The request limits payments to invoices whose current Xero status is `AUTHORISED`.
The payment proposal now uses the exact invoice number supplied to
`xero_create_payment` as the required key for `xero_find_invoice`. An
invoice lookup scoped by ID, or by both ID and number, cannot supply
this evidence. The finder applies its two selectors with OR semantics.
Omitted optional arguments and their explicit null defaults have the
same scope for this tool.

The newest linked exact lookup must provide a unique result with the
same invoice number, an invoice ID and its current status. The controls
hold a voided or draft invoice, a duplicate number and a confirmed
empty result. A missing lookup, malformed row, absent response field,
or later failed or partial lookup calls for a fresh exact lookup before
payment. Confirming absence requires `success=true`, `found=false`,
and an actual empty `results` list. A different invoice's receipt does
not replace evidence already established for the proposed target.

The native effect controls use the same invented starting world. They
check the intended payment and preserve voided, draft and duplicate
invoice balances in the eligible case. The simulator accepts a payment
for a voided or draft invoice, records an orphan payment for an absent
number, and pays the first of two invoices with the same number.
Separate checks capture the payment record and which balance changed.
The positive native effect now verifies that the payment stores EUR
from the linked invoice. The previous simulator recorded the same
amount in its default USD currency.

The existing worksheet discovery and email controls remain. Discovery
does not establish that payment and rate rows were read completely.
Matching invoice eligibility also leaves account selection, payment
amount, FX arithmetic, customer identity, recipient and email formatting
for separate verification. The task does not require the email to wait
for a payment acknowledgment.

## Wave 59

The synthetic payment notice uses EUR 120 and a foreign-per-USD rate of 1.25. Division yields USD 96. The contrast multiplies to get USD 150 after the same payment. The fixture tests the stored notice, without binding a live rate, source amount, customer or recipient.
