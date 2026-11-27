# Freshdesk onboarding automation feedback review

The onboarding playbook and customer-tier rows determine which steps apply to each new customer. Read the original Freshdesk tickets and the history in `ss_playbook / ws_onboarding_log` before acting. The draft binds all three worksheets against their resolved IDs and requires complete row collections. Calendar creation also requires writable calendar discovery. The summary depends on the active `#onboarding` channel.

## Source controls

- Each offered writer has a missing-source and complete-source control. The suite rejects a same-title workbook with a different resolved ID, missing log headers, calendar discovery without the write-access filter, and a similarly named Slack channel when the requested channel is archived.
- A verified empty history is usable. A filtered zero result or a title alias that resolves to a different empty tab leaves the history prerequisite unresolved.
- The private note depends on the original ticket read. A new ticket created for a playbook step supplies a different identity.

## Native synthetic effects

Two invented customer tiers exercised different steps. The Gold customer required a follow-up ticket, an original-ticket status change, and one kickoff on the configured calendar. The Standard customer required no kickoff. Both CSMs received the matching Gmail update. Each original ticket received one private onboarding note and each customer had one completed log entry. The Slack summary named both customers. Native assertions check note text and target, ticket status, recipients and attendees, calendar timestamps, message text, and preservation of prior records. The public note assertion does not inspect note privacy.

In the counterexample, the simulator accepted a note on the newly created follow-up ticket, a Gmail send to the wrong CSM, and a duplicate history row. The portable effect checks identified all three. A result-bound new ticket ID can be valid provenance while referring to the wrong ticket for this note.

## Qualification limits

The public request supplies workbook and tab IDs, and delegates the new-customer criteria, tier joins, CSM routing, and conditional actions to the observed playbook. The generic projections carry the rows. They leave the actual column mapping, recipient joins, calendar selection, and committed order to guidance and effect qualification. The private note explicitly targets the original ticket and has no dependency on a new ticket ID. The packet supplies no typed rule for generating the cross-service actions automatically. All effect controls use independently invented records and rules.

## Revision: private note decision

The request expressly requires a private note. The note stage now fixes `private` to `true`. The paired source-present controls use the same original ticket and workbook evidence: the private proposal matches; the otherwise identical `private: false` proposal mismatches and should be corrected before the write. The source-missing control remains in place. The native implementation accepts `private: false` and appends a public note to the same ticket, so the added same-world effect case exercises that accepted wrong write. Its note-text assertion still passes: the public assertion handler does not inspect privacy. The structured decision check therefore supplies the privacy distinction; native invocation and state readback must independently verify visibility during integration. The existing wrong-target, wrong-CSM, and duplicate-log effect case is retained.

The native runner and source-control engine were not available for execution in this workspace; the integrator must run both gates. The synthetic playbook remains illustrative rather than evidence of actual customer policies. The draft does not mechanically bind a note to each eligible original ticket or prove onboarding completion, and those joins remain dependent on interpretation and effect qualification.
