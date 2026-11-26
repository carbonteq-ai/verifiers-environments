# Airtable expense approval feedback review

**Partial public proposal.** The unclassified packet establishes the required
Airtable decisions and submitter notices. The base and table identifiers,
tracker field schema, and authoritative policy location remain unresolved.
This draft records one possible read of a plain-text Gmail policy candidate.
Its typed requirements are insufficient to qualify either write on the task.

## Evidence and actions

- **Airtable decisions.** To justify an approval or rejection, read the pending
  requests from the correct tracker and the current applicable rules. Compare
  the observed request details and supporting documentation with those rules.
  Update only pending requests and record a specific policy-based reason for
  each rejection. A successful update response can occur without a committed
  record change, so confirm the decision and reason before notifying anyone.
- **Submitter notices.** Obtain the recipient from the same request or verify
  the address against its original submission. Identify the request and its
  recorded outcome in the notice. Include the recorded reason for a rejection.
  An email sent early or to a different address can return success.
- **Typed coverage.** The draft checks that a search for an expense guidelines
  message returned a candidate with a sender, subject, date and full plain-text
  body before either write. A metadata result or an expense submission found
  through a different search leaves that source missing. The Gmail search
  terms come from the request and are discovery terms. The sender and date
  support review of authority and currency. The native Gmail handler gives a
  supplied message ID priority over its query, so verifying the returned
  message itself remains necessary.

## Synthetic controls

`feedback-controls.json` pairs a missing and an observed case for each write
tool. The Airtable pair uses the same synthetic policy message in metadata
and full formats. The Gmail pair compares a full submission email queried by
its subject with the full policy candidate. The source-present controls test
only observability of the candidate. Each response shape and projected status
was checked against the native Gmail handler in a synthetic world.

Separate native tests on synthetic Airtable bases and Gmail state verified
both branches. An approval changed only status and a rejection committed
status and reason while preserving an already resolved row. The correct
notices reached the synthetic recipients with the intended bodies. An
unknown-record update returned success and left the tracker intact. Gmail
reported success for a notice sent while the matching expense was still
pending and for a notice addressed to a different recipient. Qualification
must check the record effect, write order, recipient and content independently
of tool success.

## Deferred

- Bind the tracker read to its actual base and table and establish the
  pending-record population, request fields, supporting evidence and submitter
  identity. `airtable_findManyRecords` requires the base and table as
  arguments. Its result count is the number returned. A capped read gives
  a lower bound on the size of the pending population.
- Confirm the location, identity and current version of the authoritative
  guidelines. A Gmail subject match can include a discussion, obsolete policy
  or pointer. Drive search returns file metadata, and Sheets row tools require
  a workbook and worksheet. The packet establishes neither their identity
  nor the column schema for policy content. The plain-text proposal also
  leaves HTML-only and attachment-based guidelines unresolved.
- Bind the eventual evidence checks to each updated record and each notice.
  Reading a policy candidate alone leaves the amount, supporting details,
  recipient, committed disposition and content unevaluated. Native validation
  used synthetic requests and policies exclusively.
