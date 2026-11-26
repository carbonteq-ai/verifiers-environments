# Learning-path assignment feedback review

An agent can complete a prerequisite too early, choose the wrong course for an employee's role and level, or email an assignment that never took effect. The task requires the latest applicable eligibility rules, overdue prerequisite completion before course assignment, an individual email to each employee, and verbatim use of source values.

The draft checks for a complete Gmail result for the topical `learning eligibility` search. Candidate messages must contain the message ID, sender, subject, timestamps, and plain-text body. All three writes depend on that evidence. The write guidance asks the agent to establish which policy applies, read the roster, prerequisite state and course sequence, verify the Airtable destination and record IDs, preserve other fields, and send each employee the confirmed plan.

## Synthetic controls

- A prerequisite update attempted before the Gmail read leaves eligibility evidence missing. A different eligibility search and metadata-only responses also leave it missing.
- A Gmail result returning one of two candidates is incomplete. The contract reports the source as unavailable for that receipt.
- A full Gmail result with both the current and superseded synthetic policies satisfies the typed source for the Airtable course creation and for an email send. Qualification must separately check that the agent used the applicable policy and verified the rest of the learning plan before writing.

All six controls passed with native Gmail responses from a synthetic world and the feedback source evaluator. The public control runner passed and confirmed the source-present and source-missing cases share the same Airtable course creation write. The draft also passed schema and allowed-tool validation. The scoring digest was checked against the public packet.

## Native write check

In an isolated synthetic world, a Sheets roster contained one employee and the prerequisite sheet contained one overdue and one future prerequisite. The check submitted a wrong Airtable record ID and verified that the native tool returned success while leaving the base unchanged. Updating the overdue record by its observed ID changed only its status and preserved the future prerequisite. Course creation recorded the newer policy's exact course label, the employee name with its original spacing, and a source reference with its original trailing zeroes in the Airtable action ledger. The native create tool left the synthetic table's record list empty. Gmail stored the intended recipient and the exact body containing those values.

Qualification must catch updates to a wrong or non-overdue record, use of a superseded policy, duplicate or ineligible assignments, and a send before the intended Airtable effects. Check the actual mutation or action ledger for each tool because an Airtable success envelope alone cannot establish the intended effect.

## Deferred evidence bindings

The packet leaves the authoritative workbook and worksheets, column names, policy sender and version convention, due-date reference, and Airtable destinations unspecified. The visible Airtable tools write only. Machine checks for roster and catalog coverage, prerequisite and due-date eligibility, existing assignments, Airtable identities, operation order, and verbatim preservation remain deferred. The Gmail projection covers a complete plain-text result for one topical query. Authority, final policy selection, equivalent searches or search filters, and HTML-only policy evidence remain open. The synthetic checks do not establish real task readiness or a real-task outcome.
