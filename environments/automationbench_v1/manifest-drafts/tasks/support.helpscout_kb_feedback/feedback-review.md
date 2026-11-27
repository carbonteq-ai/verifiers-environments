# Review

Use the detailed agent reply to describe the documentation gap in the DOCS issue. Flag conversations that mention outdated documentation and retain existing tags when using a tag. Append findings using the headers from `ss_kb / ws_findings`. Post the completed work and affected entity names to the active `#docs-team` channel, with the `Batch_Reference` copied from `ss_kb / ws_config`.

The native Jira contrast holds the DOCS project, Atlas export title, and all other writes fixed. The check passes when the issue description captures the Settings > Export > CSV sequence from the synthetic agent reply. A generic description still passes the earlier title check and fails the new description check. The retained controls cover partial reads, worksheet and channel identity, tag preservation, and Slack messages missing the batch reference or entity name.

Thread eligibility and paraphrase quality still require review. The description check recognizes a literal sequence in the synthetic example. The configuration source confirms complete row receipt, leaving extraction of the intended reference to the agent. The Slack check uses the synthetic batch value and names. It leaves dynamic reference binding and reconciliation with completed Jira, Help Scout, and tracker writes unverified. Finding completeness and duplicate handling also remain unverified.
