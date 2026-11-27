# Airtable project completion and Slack notification

**Disposition** Deferred. The request supplies the Airtable base, table, record ID, status value, and Slack destination. It requires changing the existing record before announcing completion. The packet exposes `airtable_create_record` and `slack_send_channel_message`. It exposes no Airtable update or lookup. The create tool has no target-record argument and cannot verify or change the existing project's status.

The synthetic native check passed the target record ID inside the create fields and then posted to #operations. Both tools returned success. Airtable recorded a create action, while the existing record remained in progress and the other record was preserved. Slack stored the completion announcement even with the unmet prerequisite. An Airtable record-exists assertion over the destination and status can match that create action, so qualification needs a check of the existing record itself.

A separate control seeded the project as already completed and verified the same Slack message reached #operations while preserving the other channel and its messages. That control verifies the notification tool in isolation. The public packet cannot reproduce the required Airtable transition followed by Slack from the pending starting state, so the source and paired effect gates are deferred.

Reproduce the tool-contract and readback checks with `/tmp/automationbench-feedback-audit.UnWWCn/simple.airtable_update_slack_notify-native-check.py`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`.


## Wave 60 review

Both proposed writes are held. Airtable create cannot perform the required transition, even if it receives the record ID as a custom field. Slack can send to the requested channel but must await that transition. The native effect suite isolates the new create action, the misleading completion assertion shared by create and update actions, the premature Slack post, and preservation of the other channel. The additional exact-state check compares the unchanged seeded Airtable base, including rec_005 and rec_006, before and after the two wave-local native calls.
