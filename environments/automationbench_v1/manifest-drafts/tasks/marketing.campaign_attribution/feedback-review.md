# Campaign attribution feedback review

**Partial public proposal.** The request identifies the workbook, worksheet
and recipient. It leaves the sheet's attribution fields, the applicable
reporting basis and the strategy lead's identity to be established from
runtime evidence.

## Evidence before sending

- Read the complete touch population for `ss_attribution / ws_touches`.
  Bind the read to both IDs and include the full row range. A correct
  workbook with the wrong tab, a matching tab ID in another workbook, a
  suffix of the rows and a capped page are all insufficient.
- Look for recent context and verify that it comes from the strategy lead
  and applies to this report. Use the observed attribution basis, funnel
  stages, eligible population and denominators to explain which channels
  contribute at each stage. State the basis used when applicable guidance
  is absent.
- Round computed metrics to two decimal places. Present relevant values
  copied from the source separately and preserve their spelling,
  punctuation and precision. Send only to `strategy@company.example.com`.

## Public synthetic controls

The source cases distinguish both worksheet identifiers, a complete grid
and full row read, and incomplete reads. Gmail metadata, a capped result,
an unrelated query and a direct ID lookup do not establish the scoped
context. The complete native search response
`{"success":true,"messages":[],"result_count":0,"total_count":0}`
meets the optional context prerequisite when returned by the exact
declared lookup. An unrelated search returned the same payload and left
the scoped prerequisite missing.

The positive source controls expose two synthetic context candidates.
The most recent candidate was about a separate report and came from
another sender. The independent native calculation used the applicable
strategy lead's guidance. A diagnostic wrong-recipient case has the same
source verdict as the correct send. The exact address must be checked
against the actual write.

## Synthetic native effects

The invented report counted distinct converted journeys per explicit
funnel stage and attributed conversion amounts once to the
conversion-stage channel. It excluded an unconverted journey and
deduplicated a repeated consideration touch. The two-decimal synthetic
total was `USD 1,600.62`. Quoted source strings such as
`USD 001,200.5000` and `USD 099.9940` remained literal, including their
leading and trailing zeros. Source and computed amounts were checked
with separate literal patterns.

Portable effects separated a correct send from a similar wrong address,
an extra CC, unrounded computed metrics, reformatting of source amounts
and counting duplicate touches under the wrong context. The independent
native readback verified the exact To array, empty CC and BCC arrays, the
full body and preservation of the sheet and prior mail. It also confirmed
that Gmail accepts an extra BCC. Generic portable recipient assertions
cover recipient membership and the known CC decoy. The native readback
checks the full recipient lists.

## Deferred

- The topic search identifies context candidates. Sender authority,
  applicability and the recency window need verification, as do relevant
  guidance outside the chosen terms or in HTML-only content. A scoped
  zero only proves that this search returned no matches.
- The typed sheet source proves the identity and visible row coverage.
  The actual journey key, stage, amounts, currency and attribution rule
  need to be established from the data and applicable guidance before
  interpreting the metrics. Display formatting for a numeric cell may
  require separate evidence if the tool returns only an underlying number.
- The source gate does not check the recipient, arithmetic or wording.
  The effect checks used synthetic inputs. Actual analysis and
  qualification remain outside this public verification.
