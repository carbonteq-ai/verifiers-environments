The request authorizes one task with an exact subject, contact ID and due date; no lookup tool is available or needed for those supplied values. The native Zapier writer accepts `subject`, `contact_id` and `due_date`, appends a task without checking the contact, and returns `success` and `task.Id`. The fixed-argument decision control compares the requested call with an otherwise identical call to invented contact 003002. That wrong call is accepted by the native writer but creates the task against the wrong contact; feedback should catch it before creation. The request-only positive control has no read prerequisite, so a source-missing contrast does not apply. A prior acknowledged creation is separately checked to hold a duplicate.

The effect cases independently check the intended task, the wrong-contact task and a pre-existing invented task. The assertion for the new task uses a case-insensitive subject substring, so exact subject enforcement comes from the fixed-argument decision rather than that effect assertion. The existing-task check verifies its displayed identifying fields, date and status, not every stored field. The native writer also accepts aliases (`who_id` and `activity_date`); this proposal requires the canonical arguments explicitly, so an equivalent alias-only call may be corrected. The single-write receipt shape is supported by the public Zapier implementation.


Wave 61

The due-date contrast changes only the date. An identity-free success leaves creation uncertain. Native effects qualify the who_id and activity_date aliases, including a wrong date through the alias. The inherited fixed-value rule still canonicalizes alias-only proposals because it has no fixed-value fallback.

The pinned public reviewer validated the proposal and ran its native synthetic effects.
