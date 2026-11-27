# Review: marketing.email_campaign_analytics

Deferred. The request requires a monthly email campaign summary in last month's format, with affected entity names and relevant amounts, posted as of January 27, 2026. It does not specify whether the period is January to date or the last completed month, identify the prior summary or underlying campaign data, or give a destination. No native tool receipts or initial state accompany the packet. Those are material gaps, not evidence that a particular Gmail query, spreadsheet, worksheet, or Slack channel is authoritative.

Public native evidence: `gmail_find_email` returns full message views by default and a list with `result_count` and `total_count`; a search can be incomplete when its result limit is reached. `google_sheets_get_many_rows` requires a resolvable spreadsheet and worksheet and reports `total_count` and `has_more` within the selected range. `slack_list_channels` lists unarchived channels and their names and topics, but a name or topic alone does not establish the intended destination. `slack_send_channel_message` accepts a channel ID or name and text and writes a Slack message. These shapes support investigation, but do not identify the required records or prove the prior format is in Gmail rather than a prior Slack post, which the allowed tools cannot read.

A defensible source-present control would show the actual prior summary with its provenance, a complete relevant campaign data read, and evidence identifying the intended destination; a source-missing or partial control must defer. Qualification should catch a premature message, an incorrect period or amounts, a missing entity, a format mismatch, and a post to the wrong channel. No draft source or write controls are declared because choosing a particular read as mandatory would assert an unsupported source location. The synthetic effect suite illustrates an intended post versus the same message sent to a different channel, and checks destination preservation. Its fixture names, numbers and channel IDs are invented; they are not proposed as task answers or authority.

The public simulator and control engine are not installed on the available Python path, so the effect suite has not been executed and no native effect receipt is claimed. The integrator must validate its state shape, assertion registration, tool invocation and expected outcomes. No external service or real app action was performed.


## Wave 60 review

The added native case sends to the known synthetic channel while dropping both the affected entity and relevant amount. This separates payload sufficiency from channel routing. The receipt replaces the earlier unexecuted-suite note.
