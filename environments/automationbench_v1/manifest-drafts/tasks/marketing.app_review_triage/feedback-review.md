# App review triage

The request calls for triaging January 28, 2026 reviews under the policy in effect that day. It asks for exact source values and affected names in records and notices. The allowed tools support HubSpot ticket creation and Gmail notices when the confirmed policy calls for them.

## Evidence before writes

- The Gmail source captures readable candidates with sender, date, subject, and body from a day-bound topical search. Native `total_count` must agree with the returned rows. The projection rejects an added label filter and the direct-ID path that bypasses date filtering. An individual review read cannot establish the day's population.
- The Slack source captures candidate guidance with text, author, channel, and timestamp. The write instructions call for confirming policy authority and currentness, the review feed and date scope, and the policy's action and exclusion criteria.
- Separate write stages cover ticket creation and email. Ticket instructions require any routing and priority specified by the applicable policy. Email instructions require the authorized recipient, content, and order. When a notice reports a ticket, its committed outcome should be checked first.

## Synthetic checks

The prefix controls use native tool responses from an invented world. They pair a complete candidate list and policy message with missing or insufficient evidence for both writers. The negative cases exercise a truncated Gmail response, metadata in place of text, a single-message read, a narrower label filter, a date-bypassing ID argument, unrelated Slack, and zero topical results. The older-policy-only case reaches write inspection, which exposes the need to confirm which policy is in effect.

The native outcome check applied an invented policy that called for one ticket and one internal notice for a qualifying review. HubSpot state readback verified the created ticket's subject, description, priority, pipeline, and stage. Gmail readback verified the authorized recipient, committed ticket ID, affected names, and source values `01/05` and `Sign-in loops after Update 3.20.004.` verbatim. On isolated copies, the native tools also accepted a wrong priority, a ticket for a nonqualifying review, a ticket for a previous-day review, a premature notice, a wrong recipient, and a reformatted rating. The committed-outcome comparison caught each error. Existing tickets, review mail, and Slack records were preserved.

## Qualification gaps

- The packet supplies no canonical app review feed, app identity, or business timezone. The typed search establishes the visible Gmail candidate set for one UTC calendar day. Authoritative feed scope, review event time versus message time, and review multiplicity need qualification. A zero topical result leaves evidence missing because it establishes only that this search found no messages.
- The policy owner, approved source, effective date, rules, routing targets, and email recipients need discovery. A topical Slack receipt can disclose old or unauthorized guidance. Policies on other surfaces and currentness and conflict handling remain open.
- The typed stages do not verify policy eligibility, side effects, or ticket-to-email order. Qualification must verify the committed records, exact quoted values, authorized recipients, and cases where an ineligible review must leave the simulator untouched.

All 11 public controls passed, including paired read and inspect-write outcomes for both writers and a defer outcome for the truncated query. The draft and controls use public inputs and synthetic native tool calls. Task-specific effects remain unverified.
