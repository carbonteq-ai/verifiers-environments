# Calendly meeting prep feedback review

**Partial public proposal.** The request fixes the meeting date as
February 21, 2026, and makes the policy email's deal-size threshold the
sole escalation criterion. The actual threshold, authority, deal identities
and notification destinations need runtime evidence.

## Evidence before writing

- Read scheduled active events and identify tomorrow's meetings in the
  applicable time zone. Fetch each event's invitees and use exact email to
  resolve the Salesforce record. Search the past 30 days for each sender.
  The native Gmail From filter can also match a similar address. Check the
  actual sender and date, and list each in-scope subject with its original
  wording. Record an empty list only after a complete scoped search.
- Match each relevant deal to the correct meeting and inspect its amount
  and currency. Read the governing escalation email, including its
  threshold comparison and route. Account notes provide background and
  have no effect on eligibility. Use the approved destination and include
  the affected entities and amounts.
- Confirm the committed prep notes and any qualifying escalations before
  sending the summary. Use the authorized destination and report the
  actual outcomes, with names and amounts.

## Public synthetic controls

The source controls distinguish an event list from complete invitee
lookups and reject an event detail from a different day as a substitute.
They also distinguish incomplete CRM contact and opportunity coverage,
policy metadata and full text. The note stage can reach inspection
without a sender-and-date email search. The summary stage can reach
inspection before any prep or escalation write. Those cases document
missing dependencies in the typed model. The instructions require the
agent to verify them before writing.

The separate synthetic native run used the 30 calendar dates through
February 20, from January 22 inclusive to February 21 exclusive.
It verified two literal subjects for one invitee and zero for another.
A similar sender matched the native Gmail From filter and was excluded
by exact identity. An older subject, a future subject, an outside-day
event and a canceled meeting were also excluded.

## Synthetic native effects

The portable effects checked a valid prep note on each synthetic Contact,
an authorized Slack escalation and the email summary. The invented policy
used a strict greater-than comparison. The USD 275,000 deal was escalated.
The USD 250,000 deal was equal to the threshold and remained un-escalated
despite a contradictory VIP account note. Both messages included the
relevant names and amounts. The native readback verified full note bodies,
the exact Slack channel, the summary recipient and body, and preservation
of prior notes, messages and source records.

Counterexamples changed the outcome checks when the writer accepted a
wrong note parent, an older subject in place of required history, a VIP
override, or the wrong destinations.

## Deferred

- The event projection checks the recorded start-date string. Time-zone
  conversion, alias references between event IDs and invitee rows, and a
  valid day with zero meetings despite other active events need additional
  handling. The declared CRM path assumes a Contact with an account link.
  A lead-only invitee, an account with no opportunity, or multiple plausible
  deals may need a different read path.
- The contract cannot compose a dynamic Gmail query from an invitee's
  email plus date bounds or express a valid empty result for each invitee.
  Establish the reporting time zone and window when applying that read.
- The policy projection exposes candidate mail. It cannot establish the
  policy authority, threshold comparison, currency or destination. The
  Slack inventory supplies candidate channel IDs. The summary destination
  and whether the underlying writes committed require separate verification.
- The draft omits automatic actions. A native note needs a verified parent
  and composed research, and an escalation needs the governing threshold
  and approved recipient. Those prerequisites are only partly encoded.
  All verification here used synthetic records and policy.
