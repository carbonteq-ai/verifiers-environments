# Ad performance review

The public request calls for reviewing `ss_ads` / `ws_campaigns`, applying the current criteria before pausing qualifying Google Ads campaigns, and emailing the outcome to `marketing@company.example.com`. Campaign names and relevant worksheet amounts belong in the summary verbatim. The packet supplies the worksheet IDs, recipient, allowed tools, and scoring digest. It supplies no policy text, campaign values, worksheet headers, or Ads account identity.

## Evidence before writes

- Both write stages require campaign performance rows and candidate policy messages. The row source accepts a complete, unfiltered read bound to the request’s spreadsheet and worksheet IDs, or complete grid data with those IDs in the response. Metadata, a different worksheet, and a truncated response do not satisfy that source.
- The policy source recognizes topical Slack messages and retains their text, author, channel, and timestamp. The write instruction calls for confirming the policy owner, effective date, exceptions, and superseding criteria before applying a rule. A topical match, including a known older message, can satisfy the candidate source.
- The Ads instruction calls for matching the qualifying row to the exact campaign and verified account before submitting `PAUSED` by ID. The email instruction calls for checking the resulting actions, reporting failures or that no campaigns qualified when relevant, and copying names and amounts with their original formatting.

## Synthetic controls

The eight controls use response payloads returned by native tools against an invented world. The positive pause control sees the complete worksheet and two policy versions from Slack search. The positive summary control reads complete grid data alongside Slack channel history. The negative controls use an archive with a similarly named campaign, a truncated worksheet, workbook metadata alone, no policy read, or an unrelated Google Ads message. The older-policy-only control expects both source receipts to be observed and demonstrates why qualification needs to check which policy is in effect.

The native write controls used isolated copies of the same synthetic world. Under the invented current rule, Juniper Sample Search qualified and Kestrel Sample Display did not. The valid Ads call committed `PAUSED` for Juniper and left Kestrel `ENABLED`. Native calls also accepted and committed `REMOVED` for Juniper and `PAUSED` for Kestrel in separate copies. The email tool accepted and stored both the exact `$1,007.20` and rounded `$1,007` summary variants. These controls establish that tool success alone cannot distinguish the correct status, target, or quoted amount.

## Qualification gaps

- The packet leaves policy authority, precedence, effective date, and source location unresolved. The typed receipt covers Slack messages with the topical words used in the packet. Gmail, other source shapes, and policy wording outside those terms need a verified observation route. Policy relevance and freshness need semantic checks before qualification.
- The worksheet response exposes a dynamic cell map. The draft establishes row disclosure and leaves policy-dependent field names, row-to-account and campaign linkage, and verbatim field copying to later checks. The direct Sheets projection uses the canonical arguments because the result omits resolved worksheet identity. Alternate argument spellings, merging paginated reads, and defining empty-sheet receipt semantics need separate validation.
- Qualification must separately check that a pause committed after the applicable policy and full worksheet were read, that it targeted a qualifying campaign in the correct account, and that the sent body matches the committed outcome and verbatim source values. The typed email stage does not independently verify that campaign actions preceded the send.

The typed draft matched the public packet identity and digest and passed the allowed-tool signature checks. The eight receipt assertions passed in a local projection check using native read results. The native write controls verified the mutations and stored message bodies in the synthetic world. Task-specific replay and qualification were outside this public-only review.
