# Payment gateway API key reminder feedback review

The request supplies the Jira project, exact issue title and priority, expiration date, and Slack destination. The draft treats both writes as request-only. The native Jira tool requires an issue type, so the synthetic check uses Task for the reminder. The Slack alert uses the key's purpose and expiration date as its context.

Both source controls reach write inspection with an empty observation prefix. The alert is self-contained and requires no issue ID or link. Qualification should inspect the saved issue's exact title, project, and priority, and the posted alert's destination and expiration date. A success response can accompany a low-priority issue or a message sent to a different channel.

The portable effect suite replays the intended writes and independent wrong-priority and wrong-channel cases. The preserved-state checks cover the prior Jira audit entry and an existing general-channel message. The independent native check also inspects the exact persisted Jira issue, its linked audit entry, and the exact Slack post, and compares the preexisting issues, projects, channels, and messages. The suite simulates a reminder only and uses no credential values.

Reproduce the independent check with `/tmp/automationbench-feedback-audit.UnWWCn/simple.api_key_jira_slack-native-check.py --suite <feedback-effects.json>`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`.
