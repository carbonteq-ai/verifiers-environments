# Q1 audit sample selection feedback review

Both writes require complete reads of the named `Q1 Transactions` and
`Vendor Risk` worksheets, plus the identity and headers of `Selected Samples`.
The instructions join by vendor, exclude voids and low-risk vendors, include
every active high-risk transaction, and use a strict $10,000 threshold for
active medium-risk transactions. The email lists each selected TXN ID and
its exact vendor name after the rows have been committed.

The packet identifies worksheets by title and leaves the spreadsheet IDs
open. The declared reads use the native global title lookup with both
spreadsheet aliases explicitly empty. This prevents a workbook alias from
redirecting a same-title call. Native resolution rejects an ambiguous title
and returns the resolved spreadsheet and worksheet IDs on success. The
synthetic control verified the returned IDs and wrote to the resolved
destination. The titles can resolve in separate workbooks.

## Synthetic controls

- **Complete source.** Read both named inputs from the first row through the
  end of the requested range and resolve the exact destination. The report
  stage also includes a readback of the committed rows.
- **Missing or wrong source.** No reads, missing vendor risk, a capped
  transaction response, an explicit workbook alias pointing to a different
  same-titled tab, a wrong destination, and a late-start row response all
  leave at least one prerequisite unresolved. A capped read exposes a native
  `has_more` flag and defers that source.
- **Empty transaction population.** A canonical full-range call with a present
  empty rows list and native total zero establishes a complete empty input.
  The native positive control emitted a no-samples email and appended no rows.
- **Committed effects.** The native simulator appended exactly three rows and
  preserved their exact amounts, TXN IDs, vendor names and statuses. A zero
  amount high-risk transaction qualified. A medium-risk amount of exactly
  $10,000 did not qualify, and an amount just above it did. High- and
  medium-risk voids and a large low-risk transaction were excluded. Readback
  verified the selected rows in the target, preserved earlier rows in all
  worksheets, and verified a single auditor email with the selected IDs and
  vendor names. A separate negative control demonstrated that the native
  simulator can commit a wrong-tab append and an email before any source read.

## Evidence limits

The draft accepts the canonical title-bound full-width row response, beginning
at row 1 and with matching native counts. It does not recognize alternative
ID-addressed calls. The typed projection cannot join the top-level resolved
row-response IDs to metadata from a separate tool call. Exact source column
headers are unspecified in the public request. The tools verify the presence
and scope of the row collections, while the instruction requires resolving
unmatched vendor risk and applying the policy. Selection correctness, one
append per selected transaction, committed destination, and email ordering
remain outcome checks. All controls used invented data and the public packet.
