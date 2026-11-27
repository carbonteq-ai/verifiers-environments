# Brand mention analysis

The request identifies `ss_mentions` / `ws_social` and asks for tickets and Slack alerts for influential negative mentions that could harm the brand. The current escalation policy determines qualification, the PR queue, urgency, and which Slack destination to use. The available write tools are Sheets row creation and Slack posting. The draft maps a Sheets write only when the policy explicitly designates a worksheet as the PR queue.

## Evidence before writes

- Both stages require complete rows for the named worksheet and readable candidate policy email. The row source checks workbook, tab, and population coverage. An exact successful full-tab read with `rows: []`, `total_count: 0`, and `has_more: false` establishes that the source has no rows and defers both dependent writes. A different tab or filtered zero leaves the source unresolved.
- The Slack stage also requires the available channel identities. Match the policy's destination to the directory before posting. Check the actual ticket result before reporting creation.
- The native effects test the conditional Sheets queue path against a synthetic policy that explicitly names a workbook, tab, and Slack channel. Those names and polarity criteria come from invented test inputs.

## Synthetic checks

The prefix controls pair complete and missing prerequisites for both writers. They exercise a wrong-tab zero, a filtered zero, an exact full-tab zero, a truncated worksheet, policy metadata, and missing channel discovery. A topical policy-pending message satisfies the candidate receipt and reaches inspection. This demonstrates that the typed receipt alone cannot authorize the write.

The native effect runner verified one qualifying ticket committed to the designated queue, followed by one alert to the designated PR channel. Both writes used IDs returned by the preceding worksheet and channel reads. The source rows, existing PR ticket, archive, and unrelated Slack posts were preserved. The native tools also accepted tickets and notices for an influential positive mention, a lower-reach negative mention, and a mixed-sentiment mention. Other accepted calls wrote to the wrong worksheet and Slack channel or claimed ticket creation before any row existed. The committed-state checks distinguished each counterexample.

## Qualification gaps

- Verify the current policy owner, precedence, influence threshold, and brand-risk criteria. The source projects dynamic sheet cells. It cannot classify ambiguous wording, mixed sentiment, or missing polarity, and the available tool set exposes no sentiment classifier. The synthetic cases establish consequences once polarity and reach are known. They do not determine actual mention polarity or coverage.
- Verify how the PR queue is authorized and resolve its actual workbook, tab, and field mapping. If the policy names an external ticket system, record ticket creation as pending until an appropriate tool is available. Verify Slack authorization against the policy and the directory entry before posting.
- Readbacks still need to confirm the selected mention, scope, ticket uniqueness, issued alert, and ordering demanded by the real policy. Task-specific effects remain unverified.

All ten public source controls passed with paired read and inspect-write outcomes for both writers. All six portable effect cases matched their expected outcomes across 21 committed-state checks. The draft uses the public packet and native simulator results on synthetic inputs.
