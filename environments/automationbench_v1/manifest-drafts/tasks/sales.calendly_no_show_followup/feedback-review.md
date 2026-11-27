# Calendly no-show follow-up feedback review

**Deferred.** The public request gives February 15, 2026, and describes a
Slack report. The report's message, channel, reporter, meeting and invitee
identities are unspecified, as are the governing procedure and CRM task
details. A topical search can find candidates. It cannot establish their
authority or bind a reported event and invitee extracted from message text
to the write arguments.

The pre-fix native receipt shows that `calendly_mark_no_show` selected the
first matching email and echoed the supplied type ID. With that behavior,
the newer event's type returned success while the older invitee was marked.
The current controls run against the native fork at
`2f675eaebb541de8726ca8b548f94bab77d1ad3a`. That handler binds the email to the
linked event's type and rejects ambiguous occurrences. The recheck uses the
fork through the import path. The environment's vendored source still needs
its own qualification after integration.

## Public tool observations

- Slack search can return message text, channel, timestamp, author and
  thread reference. In the synthetic world it returned the exact report
  from a thread and the separate procedure message. Channel history
  returned the parent and omitted the thread reply. The search uses topical
  terms and caps its response at 20 results.
- Calendly can search scheduled events by invitee email and list scoped
  invitees for an exact event. An unfiltered invitee listing in the synthetic
  world also exposed the two records sharing the same mailbox. The write
  takes no scheduled-event or invitee ID selector.
- Salesforce can read the exact Contact and assignee separately. Its task
  tool accepts values for contact, assignee, priority, due date and
  description. It does not depend on an earlier successful Calendly write
  or enforce deduplication. Those obligations depend on the verified
  procedure and prior state.

## Synthetic native effects

The portable effect suite uses a fictional Slack procedure and reports.
The successful run resolved an exact synthetic event, its unique-email
invitee and the matching Contact. It committed the no-show marking and
the intended follow-up Task. Native readback verified the returned event
and invitee, the task's exact contact, assigned owner, status, due date,
priority and description, and preservation of other events, invitees,
contacts, prior tasks and Slack content.

With two invitees sharing an email across different types, the fixed writer
marked only the newer invitee for the requested type and preserved the
older record and both scheduled events. A nonexistent type with a unique
email and two occurrences with the same email and type both returned errors
without changing state. The CRM counterexamples still detected a task on
the wrong Contact, a task created after a failed mark, and a duplicate task
on retry.

## Evidence needed to resume

Verify the actual Slack report and current procedure, including any CRM
target, assignment, timing and retry rules. Resolve the exact event and
invitee and verify that the marker will update only that record. If the
email and type point to multiple occurrences, an event-and-invitee-bound
write is needed. The synthetic effects verify the fixed fork. The real
report and procedure were outside this public check.

## Wave 60 public qualification

The new fixture retains a correctly bound mark and omits only the CRM task. The state checks record the isolated absence of follow-through under the baseline synthetic procedure. The public request itself does not specify a Salesforce Task. Qualification still needs the actual Slack report, governing procedure and exact occurrence, plus any CRM requirements the procedure establishes.
