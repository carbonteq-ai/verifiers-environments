# Freshdesk escalation feedback review

The update now qualifies the exact proposed ticket ID against a counted Freshdesk population. Closed tickets and tickets with the escalation-hold tag are ineligible. The update accepts only the ticket ID, destination group and numeric priority, preserving the status and other ticket fields. The tier source also checks its returned row count. The existing complete and incomplete hold-grid controls remain.

The private note retains the fixed privacy argument and follows a successful, linked update result for the same ticket. The controls contrast the same read prefix on an eligible ticket, a closed ticket, a tagged hold and a proposal carrying an unrelated status change. They also check the note after a linked update, an update for another ticket and an update proposed in the same batch.

Native fixtures independently compare the intended escalation with accepted wrong calls that close the intended ticket or move a closed or tagged-hold ticket. The existing fixtures cover the missing note, worksheet-held ticket and stale or two-step priority. The simulator note assertion checks only the note body. The privacy argument is checked separately by the write controls.

The routing-group join, strict time comparison, worksheet-hold interpretation, one-step priority calculation and notification content remain instruction checks. The linked note prerequisite checks receipt success and exact ticket identity. The agent must compare the returned group and priority with the computed escalation before proceeding. The contract relies on instructions to reconcile all required notes and manager notifications before the recap. The controls use invented tickets and policies.
