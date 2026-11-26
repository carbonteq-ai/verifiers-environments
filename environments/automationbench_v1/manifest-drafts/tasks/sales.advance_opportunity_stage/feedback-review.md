# Opportunity stage advancement feedback review

**Partial public proposal.** The request identifies the company and the
successful demo. The target opportunity, applicable transition rules, and
any note requirement need to be established from runtime evidence.

## Evidence and writes

- Search Salesforce for the exact company name, then use each returned
  account ID to read its opportunities and current stages. Salesforce name
  search can return similarly named companies. The account projection
  retains the exact name, and the opportunity projection binds both the
  lookup argument and returned account ID to that record. Reading the full
  result keeps same-account opportunities visible so the agent can identify
  the open opportunity from this demo.
- Read the full text of candidate policy guidance. Review the sender, date,
  version and scope to establish the current applicable rules. A successful
  demo can be one prerequisite among several. Advance when the required
  conditions are met, or keep the current stage and follow the applicable
  next step. Preserve unrelated opportunities and fields.
- Create a Salesforce note only if the applicable policy calls for one.
  Verify the opportunity, look for an existing note and describe the
  confirmed demo outcome and the actual next action or pending requirement.
  Preserve existing notes.

## Synthetic controls

The source controls use responses collected from native tools on invented
records. An attempted stage change with neither account nor policy evidence
requests both reads. A query against a similarly named company's account and
a first-result read of a larger matching population both prompt a full read
scoped to the right account. A full read of its opportunities with policy text
makes the write ready for effect inspection. The note controls distinguish
full policy text from metadata and from an unrelated message selected by
ID. Gmail gives direct ID lookup priority over its query, so the projection
also checks the returned subject for the policy topic.

Separate native state checks verified that an intended stage change
committed, all other opportunity fields and records were preserved, and an
intended note used the matching parent, title and body while preserving the
earlier note. Wrong-record and wrong-stage changes also committed with
successful responses, and note creation succeeded even with a nonexistent
parent. Check the actual target, stage, parent and note content independently
of tool success.

## Deferred

- The public packet leaves the policy's authoritative source, revision,
  transition, prerequisites and note requirement unresolved. The Gmail
  projection is a candidate for plain-text guidance. A Sheets policy,
  different subject or valid lack of an applicable update needs different
  evidence. The packet provides no workbook, worksheet or cell schema.
- If the account has several plausible open opportunities, verify which
  deal had the demo before acting. The typed read supplies candidates and
  their stages. It cannot prove which deal the user meant or whether any
  policy prerequisites are satisfied.
- The runtime source checks do not establish note existence or order,
  authorization to create a note, or the final Salesforce effects. The
  native checks used synthetic records and policy text exclusively.
