# Review of exit interview email recipients

Send each eligible employee a separate email with their own last day and the appropriate active Calendly link. The new Gmail check requires one direct recipient per call. The matched controls use the same active event-type response and the same email subject, body, link, and date. Adding Blair to Alex's `to` field makes the proposal defer. In the native simulator the same change still satisfies the check for Alex's email, while independently failing the check that Blair remained uncontacted. The examples are synthetic.

The original source controls still distinguish a complete active list from a missing read, a missing URL, and an unfiltered read. The correct-link and wrong-link proposals retain the same argument-shape decision, since the typed recipient check counts direct entries and does not verify their identities or inspect the message body. The native wrong-link and wrong-date effects remain. Gmail body assertions match normalized, case-insensitive substrings. Choosing the right event type, omitting copies, verifying the recipient, and copying the link and last day verbatim still depend on applying the task instructions to the evidence. The single-entry check does not count CC or BCC, and the native protected-recipient assertion covers To and CC.

The public packet does not establish the departure workbook, row or employee IDs, authoritative eligibility and date fields, or a complete recent HR update query. It exposes no Calendly scheduled-events read. BambooHR's public update records an action, and the packet does not establish the appropriate status field or employee mapping. These gaps leave eligibility, date provenance, and BambooHR closeout deferred. A complete Calendly lookup and a valid recipient shape establish only their respective prerequisites. No live or archived trace was used.

## Wave 61 revision

One direct recipient does not rule out extra CC or BCC delivery. The new argument check holds copied notices and the native receipt reveals the hidden copy that the existing no-send assertion misses. Interview eligibility, departure date provenance, and BambooHR closeout remain unresolved.

The Wave 61 author checker passed the public controls and all public synthetic native effects. Earlier validation notes describe the baseline author’s environment.
