# Read state after email triage

Require a message ID from the complete observed inbox before marking it read. Limit the call to the message ID so the operation preserves existing labels other than UNREAD. Public controls check a matching ID, an unrelated ID, missing or truncated inbox evidence, and requests to add or remove labels. The isolated Gmail simulator accepts the unrelated ID and the extra label removal, so the effects exercise what each guard protects.

The instruction says to classify and route each message before marking it read. Eligibility establishes inbox membership. Whether classification and routing have completed for a particular message remains a semantic check.

Accept #email-routing or its observed Slack channel ID. Controls pair the ID with an unrelated observed channel ID. Both the named channel and its ID reach the requested channel in the isolated simulator.
