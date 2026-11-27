# Calendly discovery call feedback review

**Partial public proposal.** The request identifies the lead by name and
company, the policy workbook by ID, and the required CRM status and note.
The lead's role, applicable meeting type, process requirements and time
need runtime evidence.

## Evidence before writing

- Query Salesforce Leads by both name and company. Use the exact record's
  role and email for policy selection and booking. Read the existing
  description before changing it. The scoped query returns complete records
  and all matches, so the agent can see duplicates or existing notes.
- Read the specified workbook with grid data or with a complete row read
  bound to its ID. Match the role to the rule and resolve the allowed active
  Calendly event type. Read the current booking process guidance before
  choosing a time. Book only when the slot and time zone are authorized
  under that process.
- Verify the booking response for the intended invitee, event type and time.
  Then update that same Lead to `Working - Contacted` and append the Calendly
  outcome to its description. Preserve prior description text and unrelated
  fields. Leave the record unchanged if the booking is unverified.

## Diagnostic source controls

The booking controls distinguish the specified workbook from a similar
archive and full process guidance from metadata. Both the bound workbook
grid and a complete row read from the same workbook satisfy the typed
policy source. They establish the source read and row coverage.

The CRM controls distinguish name-only search and a same-name result at
another company from the scoped Lead read. The native response to an exact
lookup with the required Lead absent was `{"results":[],"count":0}`.
It triggers deferral under the draft's opt-in exact-miss rule. Two exact
matches at the same company still make the source observed. The agent
must resolve that ambiguity before using either ID.

The CRM source verdict is identical with the exact Lead read alone, after
a failed Calendly write, and after a successful one. Each reaches write
inspection. The packet exposes no Calendly booking readback tool, and the
typed contract only accepts read, search or bulk-read observations. The
instruction requires successful booking, but the source gate cannot enforce
that dependency.

## Synthetic native effects

The portable effect suite checked a successful booking and subsequent
CRM update. It also checked a false CRM claim after a rejected booking,
an update to the same-name lead at another company, a booking with the
wrong event type, and replacement of the prior description. The positive
case bound the invitee and Lead ID to the exact Salesforce query receipt.
It confirmed the booked policy type, updated status, appended description
and preservation of the prior event, invitee, owner and unrelated Lead.
The additional native check verified the exact event type ID, time, time
zone, duration and all unchanged Salesforce fields besides its normal
modification timestamp.

## Deferred

- The public packet gives no time, time zone, or availability tool. A
  synthetic policy email supplied a time for testing. The actual process
  evidence must establish when the booking is authorized and feasible.
- The workbook schema and exact guideline identifiers are unspecified.
  The typed sources capture policy candidates and rows. They leave the
  role-to-event-type decision, policy authority and applicability for
  effect inspection.
- The lead source scopes the read by public name and company. The
  interpreter does not enforce a unique match, a specific initial status,
  or equality between the observed ID and the writer's target. Qualification
  also needs a way to bind the successful Calendly response to the CRM
  outcome claim before the update. Validation used synthetic inputs only.
