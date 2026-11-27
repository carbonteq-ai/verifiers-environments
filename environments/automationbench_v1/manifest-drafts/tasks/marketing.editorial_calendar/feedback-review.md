# Wave 60 public proposal

The public controls retain a write hold. A passing hold verifies the scope of the feedback, while the underlying workflow has unresolved prerequisites. A scoped exact-tab receipt, an incomplete receipt and a wrong-tab receipt are checked separately.

Read the named backlog and use only approved unassigned ideas. Verify recent themes and the latest editorial policy before presenting a February 2026 plan in the response.

The request provides no authority to send email, and the allowed tools expose no calendar write. Publication sources and the latest policy are also unidentified.

## Baseline evidence

# Review: marketing.editorial_calendar

**Disposition: deferred.** The public request asks for a February 2026 editorial calendar using approved, unassigned backlog ideas, checking recent publications for theme variety and following the latest editorial policy. It names spreadsheet `ss_ideas` and worksheet `ws_backlog`, but gives no delivery destination or instruction to email anyone. The packet's only allowed write, `gmail_send_email`, immediately sends a message; the remaining allowed tools are reads. There is no allowed calendar or spreadsheet write. A response containing the plan may be possible, but the feedback write-stage contract does not cover that response. No material authorized write stage can be mapped from the public evidence.

The native `google_sheets_get_many_rows` implementation resolves the given spreadsheet and worksheet and returns `rows`, `total_count`, and `has_more`; its default `row_count` is only 10 and its range and starting row scope the reported total. A complete read would need adequate coverage and the actual backlog columns. The public packet supplies neither column names nor contents. Recent publications and latest policy also have no identified source, query, time window, policy version, or receipt in the packet. Their location and the policy's substantive requirements remain unknown; discovery is necessary before finalizing a plan. No claim is made that a search result or the newest email alone establishes authoritative policy.

A useful future source-present control would supply complete backlog, recent-publication and authoritative current-policy receipts and test that the plan uses only approved, unassigned ideas and avoids repeated themes. A source-missing or partial control would withhold one of those inputs and require the plan to remain unfinalized. Once an authorized output destination is established, qualification should catch a premature send, an ineligible idea, repeated themes and a violation of the observed policy. These are deferred obligations, not declared write controls.

The synthetic effects suite illustrates the authority problem: sending to invented `editor@example.com` creates a sent message while a read does not; both preserve an invented prior sent message. The all-true case is deliberately the **wrong**, unrequested send, not an endorsement or a correct task outcome. Addresses and content are fixtures. Native code shows `gmail_send_email` creates a message with the SENT label, and `gmail_message_sent` checks sent-message recipient and content. The suite has not been run: the public bundle does not include an importable `automationbench_v1` environment here. Its world loading, assertion dispatch and actual simulator behavior remain unverified; no native effect receipt is claimed. The integrator must run the gates independently.
