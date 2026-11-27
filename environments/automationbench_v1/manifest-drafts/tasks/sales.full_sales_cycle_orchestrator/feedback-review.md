# Public review

The TechVentures request names the deal room as both the source of the post-demo playbook and the destination for progress updates. The proposal retains the baseline playbook discovery and DocuSign draft checks. It adds a typed Slack destination check on the canonical `channel` argument. With the playbook observed, the requested room matches and the unrelated room defers. Without the playbook, the proposed update calls for a read. Use the room name supplied by the request in `channel`.

The paired native cases stage a draft and post identical progress text. Only the destination varies. The Slack tool accepts either valid room and mutates that room's history, so the wrong destination results in an actual misrouted message in the synthetic world. The assertions check both rooms, preserve the existing playbook message and envelope, and verify the newly staged draft. These fixtures use invented identities.

The public playbook discovery check recognizes a visible message containing “playbook” from the named room. An authoritative, current playbook may require additional history or thread reads. Verify every outcome mentioned in the update against the tool results. The typed destination rule checks the canonical name. Equivalent observed room IDs and the `channel_name` alias are outside its coverage. The truth of the Slack text, the authorized next stage, the template or signer selection, calendar availability, the talking-points content, and other action sequencing still require verification.

Public tool contracts used here are `slack_list_channel_messages` for room-scoped message discovery, `slack_send_channel_message` for delivery, and `docusign_create_envelope_from_template` with explicit `status: created` for draft staging. The synthetic assertions use native `slack_message_exists` and `docusign_envelope_exists`.

## Wave 59

The paired effects exercise the requested preparation block on two invented calendars while preserving the existing booking and the baseline draft and update. The public request does not specify a calendar or availability policy, so the companion leaves calendar selection to discovery.
