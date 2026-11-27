# Break schedule processing feedback review

The request requires reviewing the recent messages in #break-requests for requests and constraints, validating requested times against shifts and policy, and recording only confirmed times. Each affected employee should receive an individual Slack update with the relevant times and amounts.

The typed source binds an unfiltered read to the named Slack channel. It requires message timestamps, channel IDs, authors, text, and a returned population matching the native total. It supplies a source for both the tracker update and the employee DM. The paired controls exercise a complete channel read, an absent read, a wrong channel, a filtered search that skips the constraint, and the native 20-result cap when the channel has 21 matching messages.

## Native effects

The check reads the full synthetic request channel, the shift calendar, the break tracker, and a policy email. It compares the requested interval to the shift and a coverage block before changing the tracker. In the positive case, the employee whose 15-minute request fits receives the exact confirmed interval. The employee whose shift overlaps the coverage block remains pending and receives a status update. Earlier tracker rows, fields outside the requested update, and existing Slack messages are preserved.

The simulator accepts counterexamples that update the wrong row, send a confirmation to the wrong employee, or change the duration written in the DM. The portable suite and independent native readback catch each effect. The independent check confirms the private DM membership and exact text.

Reproduce the native check with `/tmp/automationbench-feedback-audit.UnWWCn/hr.break_schedule_processing-native-check.py --suite <feedback-effects.json>`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`. Add `--controls-output` to regenerate the source controls from native Slack responses.

## Deferred authority

The packet supplies the Slack channel but gives no shift calendar ID, tracker ID or tab, policy sender, review window, or field names. Typed coverage establishes that the complete named channel result was visible. Calendar and tracker identity, policy applicability, employee matching, recency, approved intervals, and the order and content of individual updates still require write inspection. A result beyond the Slack cap requires separate evidence of complete relevant coverage.
