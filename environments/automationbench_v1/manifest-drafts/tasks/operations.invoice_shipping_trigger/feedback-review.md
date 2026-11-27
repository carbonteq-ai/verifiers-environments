# Review: operations.invoice_shipping_trigger

The request requires the complete line-item data before creating the shipping item or emailing the warehouse. The draft covers those two write prerequisites. The native `google_sheets_get_many_rows` implementation returns `success`, resolved spreadsheet and worksheet IDs, `rows` containing `cells`, `total_count`, and `has_more`; its `row_count` is a limit and its range and first-row arguments scope the population. The draft requests A:Z from row 1 with a limit of 1,000 and matches the explicit IDs and arguments. A larger population remains unavailable, rather than treated as complete. It does not infer a successful zero-line shipment from an empty response.

The synthetic present control has two invented line items and a complete count; the missing control has no read; the partial control declares three rows but returns two and has `has_more: true`. These exercise both mapped writers. The native effect suite contrasts a shipment item and email reporting the invented expedited line's quantity 2 and value 50 with writes reporting 60, and checks preservation of the ordinary line. A successful tool call alone is not evidence of correct contents.

The source only establishes that complete row objects were read. The public request does not supply actual worksheet headers or values; `cells` presence cannot validate the invoice match, suffix, numerical data, calculation, count semantics, or the email and item contents. These must be reviewed against actual returned rows. A-Z assumes the needed columns fit within that range; the native handler can expose only the selected columns. The effect example interprets item count as number of matching line items, not total units; that interpretation is untested. The synthetic assertions use substring matching for email and do not prove exclusivity or detect all extraneous content.

Status and date updates are not mapped: the native create response is assembled by a shared response builder whose concrete resulting ID path is not established by the visible fixture alone, and the public request provides no board column IDs. The permitted create tool accepts a name but no column values; representing the count and value in the name is a synthetic illustration, not proof of the board's intended layout. A later update must target the created item and set Pending and 2026-02-11 on the correct columns. No action rules are declared. Review these omissions and the effect and source checks in the integrator environment before admission.

Local execution of the public controls was attempted, but `abce` is not installed in the provided environment (`ModuleNotFoundError`). Native effect execution and contract compilation are likewise untested here; the integrator must run both gates. All fixture contents are invented, apart from public request identifiers and recipient.

## Receipt-backed totals

The receipt-backed draft checks the stated total in both the board title and the
warehouse email. It requires a complete scoped line-item receipt and a
separate observed exclusion rule before multiplying quantities and unit
prices. The arithmetic uses whole quantities and exact cents. Partial,
failed, or superseded lookups cannot reuse an older total. The rule holds
on an ambiguous recall note rather than guessing its effect.

The integrator ran 19 decision and three native effect cases. A correct
total accompanied by a held part still fails the independent preservation
check. The model comparison uses invented rows returned through native
lookups. Four fixed-decoding continuations produced the correct amount in
both writes. The 90-token note appended a literal `None` as the Gmail
signature. The retained 96-token note omits the signature and passes the
readback. The complete shipping workflow still needs independent checks
for the part list and the complete email content.

## Follow-through on the created Monday item

The later status and date writes now take the typed item ID from
`monday_create_item` at `results[0].id`. The engine checks the board and exact
invoice token in both the producing call and its earlier acknowledgment.
An unrelated create, including a longer reference sharing the invoice prefix,
is excluded before checking uniqueness. A second eligible create or an
unconfirmed matching attempt makes the target unresolved.

Both updates have a native check that binds its target directly to the named
create receipt. With synthetic column IDs, both tools accept updates aimed at
another item even though the checks for the intended item fail. The public
request gives the board, date and status label. The actual column IDs still
need verification. The proof uses simulated action records as readback.
