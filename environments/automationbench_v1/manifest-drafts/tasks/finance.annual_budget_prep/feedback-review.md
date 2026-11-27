# Annual budget preparation feedback review

The append guidance requires the named `Rate Card` worksheet, a complete
Rate Card rows response, visible `Scope` cells in that workbook, and the
`2026 Budget` worksheet and headers. The email guidance uses the same inputs
and directs the agent to report consolidated Salaries, Travel, and Software
totals to `cfo@company.example.com` after the appends. Both stages preserve
copied values and affected department names; both exclude departments marked
`Exclude` from their effects. Otherwise an agent could guess rates, apply one
rate to all categories, include an excluded department, write to a similarly
named tab, or send totals before the intended worksheet has been updated.

## Synthetic controls

- **Append with evidence.** Look up `Rate Card`, read its rows in full, read
  the workbook grid and the department input rows, and resolve `2026 Budget`
  in the Rate Card workbook. All four modeled sources are observed.
- **Append with missing or wrong evidence.** With no reads, the workbook
  lookups are blocked by the missing Rate Card identity. Reading `Rate Card
  Archive` and resolving a same-named destination and Scope cells in a
  different workbook leaves the rate rows, Scope cells, and destination missing.
  A Rate Card response with `has_more: true` leaves the declared row lookup
  unavailable until the complete result is obtained.
- **Email with and without evidence.** Reading the Rate Card alone leaves the
  workbook Scope cells and destination missing. The complete-read case also
  includes the `2026 Budget` readback immediately before the email stage.

Synthetic calls went through the task-scoped limited Zapier toolset. The
positive control appended exactly two rows, skipped the excluded department,
and read the destination back to verify the exact department names and
unrounded amounts. The simulated Gmail state held one message with the exact
computed category totals and names. A separate synthetic run confirmed that
the tools can successfully append to a same-named worksheet in the wrong
workbook and send an email before any rows are present in the intended
destination. Those successful tool responses are insufficient to establish
the requested effects.

## Evidence limits

The draft links the `2026 Budget` destination and the Scope grid lookup to the
Rate Card workbook. The request gives worksheet names without explicitly
stating that the tabs share a workbook. The Rate Card typed row source accepts
a grid projection for a complete named tab or a title-addressed `A:Z` row
call with explicit `first_row: 1`. Get Many Rows does not return the resolved
spreadsheet or worksheet ID, so the row projection cannot confirm that the
rate data and the linked workbook have the same identity when there is a
second tab with the same title. ID-addressed row calls and calls that omit
`first_row` are deferred by this projection.

The public request does not specify a department input tab or the exact
headers for rates, baselines, and department names. The model can establish
that Scope cells are visible in the same workbook, but it cannot prove that
the Scope header and cells match a particular tab or that those cells cover
every department. Grid data is capped at 20 rows per worksheet. The review
therefore does not assert coverage of all department baselines, the complete
in-scope population, or the mapping of individual categories to rate fields.
The instruction asks the agent to apply the rates and preserve values. The
growth calculations, per-department row count, applied destination, exact mail body,
and ordering of successful appends before email require separate outcome
verification. The synthetic readback exercises these obligations with
invented data. The unclassified task's simulator state, scoring definitions,
and traces were outside this public-only review.

## Revision: recipient decision

The email stage now fixes the native `to` argument to the address explicitly requested. The complete-read and budget-readback prefix is identical in the matching and mismatching controls: the latter proposes `controller@company.example.com` and should receive a mismatch and correction to `cfo@company.example.com`. The native sender parses and stores the supplied `to` address without enforcing the requested recipient, so it accepts that wrong call. The synthetic effect cases compare the same message and pre-existing budget rows for both recipients, checking delivery and preservation of each row independently. The Gmail assertion normalizes numbers and does not by itself establish exact body formatting.

This revision preserves the source checks and append guidance. It does not structurally establish that every required row was appended before the email: the number and identity of departments depend on discovered data, and a single fixed receipt would not prove complete coverage. A readback or successful individual append is not equivalent to proof of all required appends. The pre-existing synthetic readback control is evidence for the recipient decision, not an ordering check. The source and native-effect runners were not available in this workspace; the integrator must run both gates. The invented fixture assumes the given workbook structure and amounts, and the public evidence gaps above remain unresolved.

The integrator uses a native absence assertion for the other recipient, so the positive case passes every check and preserves both budget rows.

## Wave 57

The budget append now rejects a blank effective row payload even when the workbook reads succeed. The native pair preserves both existing budget rows and uses the supported values alias to show that the third row is counted even when empty. The public shape check preserves native aliases and does not establish category calculations, inclusion, correct row headers, recipient content, or completion of all appends before email.

The Wave 57 local receipt records public-control and native-effect results from the current sibling sources. Prior gate limitations above describe the baseline revision.
