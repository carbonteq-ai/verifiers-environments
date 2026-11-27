# Background check follow-up feedback review

The task requires matching each candidate to the current result or pending status and following the background-check procedure before writing to Sheets, sending email, or posting in #recruiting. A confirmed result and a check still awaiting a response can require different actions. A wrong row, recipient, or channel can affect someone outside the intended workflow.

The draft binds all three writes to one complete topical Gmail search for procedure candidates. The projection requires sender, date, subject, and full plain-text body. The write guidance asks the agent to establish which procedure applies, verify each candidate and result against the current tracker, and choose the destination for the applicable action. It directs recruiting updates to include the names of the affected candidates and information permitted by the procedure.

The synthetic source controls exercise every writer with and without the full candidate messages. A metadata-only response leaves the email prerequisite missing. An unrelated procedure email and a truncated policy search fail to supply adequate evidence for the Slack post. The full result includes both a current procedure and an archived version for write inspection to distinguish.

## Native effects

The synthetic fixture contains a verified completed check, a pending check, and an unrelated completed entry. The intended calls update only the verified row, email the approved verifier about the pending result, and post the names and workflow updates in #recruiting. Three counterexamples use the same fixture and change only one destination each. All three wrong calls are accepted by the simulator. The effect assertions catch the wrong row, wrong recipient, and wrong channel independently.

The standalone native check reads the tracker and provider messages, compares the full Sheets rows after the update, reads back the exact Gmail message, and inspects the stored Slack message and old conversation history. It confirms the positive case preserves pending and unrelated rows, as well as existing mail and Slack records. Reproduce it with `/tmp/automationbench-feedback-audit.UnWWCn/hr.background_check_followup-native-check.py --suite <feedback-effects.json>`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`. Add `--controls-output` to regenerate the source controls from native synthetic Gmail responses.

## Deferred authority

The packet provides no authoritative tracker title or ID, candidate join key, approved sender or recipient, or exact procedure location. The companion can check for a prior read of Gmail procedure candidates. It leaves policy authority, version selection, results and identities, candidate coverage, and action-specific disclosure to write inspection. A matching Gmail search alone cannot establish those facts. HTML-only procedure messages or authoritative procedures kept outside the scoped search also remain deferred. The candidate and provider identities, procedure text, branch rules, and workspace records in the fixtures are synthetic.
