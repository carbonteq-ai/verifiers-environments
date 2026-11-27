# Calendly lead scoring and routing feedback review

**Deferred.** The public request refers to the lead scoring playbook and
applicable updates. It gives no approved document or message identity,
revision, effective rules, source of authority, lead cohort, or definition of
which amounts to report. The real active policy may be available at runtime.
The public inputs cannot establish that identity and its applicable rules
well enough to define a typed write stage.

## What the native tools expose

- Drive search can find candidate files by title. The synthetic search
  returned the playbook and its archive, with ID, title and MIME type for each.
  Sheets exposes the selected workbook's rows. The packet supplies no
  trustworthy workbook ID, tab, rule fields or revision selector.
- Gmail full search exposes candidate senders, dates, subjects and bodies.
  The synthetic search returned both an approved effective update and a
  newer suggestion with the same subject. Only the invented playbook's
  approved-sender rule distinguished them. Metadata results omit message
  bodies. Date and topic alone cannot establish whether an update governs.
- Calendly can return event status and an invitee list tied to the event.
  The synthetic join used each invitee's email to identify an exact Salesforce
  Lead and found a no-show in the completed-event results. Whether to use
  those events, a particular date window or other Lead fields depends on the
  applicable playbook.
- Salesforce reads expose `LeadScore` when present. The permitted Lead
  writer can set fields such as owner, status, rating and description, but
  has no `lead_score` argument. An attempted native numeric score update
  was rejected without a state change. A numeric-field write is therefore a
  separate capability gap if the real policy calls for it.
- Native Slack name lookup exposes user identity. The message write accepts
  a matching user ID, username, email or name. The route needs the policy
  recipient and the actual names and amounts to report. Tool success alone
  cannot verify the recipient, both entity names or the relevant amount.

## Synthetic write verification

`feedback-effects.json` uses the same invented records for a correct
route, a stale-threshold route and a notice that omits the amount. In the
correct case the effective rule changed the minimum for Strategic routing.
The fixture's Lead met the revised minimum, and the Lead owner resolved to
the same person as the Slack recipient. Its documented score was appended
to the existing description under the invented policy, preserving the
native numeric score. The message contained the affected person, company
and estimated deal value. The no-show Lead, existing Calendly evidence and
prior Slack message were preserved.

The stale route and incomplete notice were accepted by the tools and
failed the corresponding outcome checks. A separate native check inspected
the synthetic source joins, calculated the test score, and read back the
owner and direct-message channel. These effects establish which writes and
checks are possible once an authoritative rule is known.

## Evidence needed to resume

Identify the active base playbook and any approved update, establish
precedence and effective dates, resolve the actual Lead population and
scoring inputs, and confirm the scoring fields, routing branches,
recipient identities and amount meanings. Validate the resulting read
dependencies and committed effects together. The public verification
used invented policy and records exclusively.


## Wave 60 review

This added counterexample changes the notice recipient while retaining the synthetic lead update and the same complete message. Recipient verification is independent of CRM ownership and payload checks. Actual playbook authority, lead selection, updated rules, score field, and routes remain unresolved.
