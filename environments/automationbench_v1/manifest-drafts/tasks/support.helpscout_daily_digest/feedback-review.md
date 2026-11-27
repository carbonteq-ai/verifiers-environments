# HelpScout daily digest

The Gmail draft checks that To contains exactly one recipient, as the request sends the digest to the team lead. The source pair holds conversation and user evidence, subject, and body constant while adding a second To recipient. The native Gmail pair sends the same synthetic digest in both cases and checks the exact To list in the send receipt. The simulated second recipient receives a copy even though the intended recipient is still on the message. All original Slack and missing-source controls are retained.

The HelpScout user list exposes email and account role. It supplies no authority for identifying the team lead. A passing To-count check leaves that identity unresolved and does not cover Cc or Bcc. Slack channel selection, complete eligibility and verbatim subject coverage, email status and escalation coverage, and empty-population handling still require review. The Slack fixture verifies selected inclusions and exclusions.
