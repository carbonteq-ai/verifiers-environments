# VIP inbox mark-read review

The January 15, 2026 request delegates eligibility and processing actions to an email policy. The public packet gives neither its location nor its contents. This revision checks the observable inbox boundary for `gmail_mark_as_read`. The proposed `message_id` must identify one message carrying the `INBOX` label in the latest complete, unfiltered inbox lookup. A match verifies inbox membership only. The model still needs to establish the policy and verify VIP eligibility before writing.

The native Gmail finder returns messages and a matching total. A complete scoped response supports the membership check. A filtered result can supply message data and still leave target qualification unavailable. The projection uses the message ID, sender, and label IDs. The serializer may omit a null subject, so a subject is optional for this gate. The lookup requests up to 100 messages and defers when the response supplies fewer rows than its total.

The source controls retain the missing-read and complete-read cases. The new same-prefix pair proposes the observed inbox message and the archived message against the same complete receipt. It expects `matched` and `protected`, respectively. Additional controls verify the result without a subject and the qualified writer's response to a filtered or incomplete lookup.

The native suite starts each case from the same invented inbox and archived message. Both mutations follow the same inbox lookup. The correct call sets the inbox message's read flag, removes its `UNREAD` label, and preserves its inbox membership and the archived message's unread state. The native writer also accepts the archived ID. That call clears the archived message's unread label and leaves the inbox message unread. A stop with no mutation also leaves the selected message unread. Native acceptance and successful task effects are separate checks.

The public gate covers the inbox membership contrast and synthetic readback only. The policy source, VIP membership, effective-date rules, omitted eligible members, optional label mutations, and other policy-dependent writes need independent qualification. The task packet supplies no authority to assume their exact shape, so this revision leaves them unmapped.

## Wave 63 qualification

The mark-read stage now isolates reading status from optional label edits. The same observed inbox member can be marked read, but removing INBOX piggybacked on that call is held. Native effects show an accepted call also removes INBOX. The policy may authorize later label actions, which still require policy evidence and separate qualification.

All packet and simulator examples are public or synthetic. The author receipt records the current qualification result.
