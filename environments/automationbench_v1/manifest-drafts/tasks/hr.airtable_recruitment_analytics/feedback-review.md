# Wave 60 public proposal

Deferred. No authoritative recruitment base or workbook, open-role population, or manager-to-email binding is identified. Airtable reports the number returned and cannot prove completeness of a capped read.

Send each verified manager only their open roles. Flag strictly more than 45 days and strictly fewer than 3 interview-stage candidates, and give cost per applicant for every listed role without altering copied values.

## Baseline evidence

# Recruitment analytics feedback review

**Disposition** — deferred pending a public binding for the recruitment records and manager contacts.

The request calls for one pipeline summary per hiring manager covering that manager's open roles. Flag a role only when its age exceeds 45 days and its interview-stage candidate count is below 3. Include cost per applicant for every open role and preserve copied source values verbatim. An age of exactly 45 days or a count of exactly 3 interview-stage candidates leaves the role unflagged. Closed roles stay out of the summaries.

Before `gmail_send_email`, the agent needs authoritative recruitment records for the open-role population, the age and interview-stage count for each role, the reported cost per applicant or the source inputs needed to calculate it, and a verified manager-to-recipient match. The public request supplies none of the Airtable base or table identities, worksheet identities, field names, or date context needed to resolve them. Airtable requires `applicationId` and `tableName` as exact identifiers or names. The available Google Sheets calls also require a source identity or worksheet title. The allowed tools contain no Airtable base or table discovery action.

Native synthetic Airtable reads confirmed that identical record payloads can come from different base and table pairs. The response exposes record IDs, `fields`, and the returned `count`. It carries no base or table identity, total matching count, or truncation flag. A read capped at one returned a count of one from a synthetic five-record table. A response-shape check alone would accept the wrong source, and checking `count` against the returned list would also accept that capped response. A typed source needs an authoritative public identity and a documented unfiltered, uncapped read or an authoritative population count before it can support a complete summary.

Native synthetic Gmail writes exercised the expected effects with two hiring managers. The positive control checked each committed message's recipient, subject, and body. Role A at 46 days and 2 interviews and Role E at 50 days and 0 interviews were flagged. Role B at 45 days and Role C with 3 interviews stayed unflagged. Closed Role D was omitted. Costs such as `$12.3400`, `$8.500`, and `$9.990` kept their source formatting. Two negative controls deliberately sent a summary to an unrelated address or changed a cost and flagged a role at the age boundary. Both failed the committed-message check.

The evidence-present and wrong-source writes need a public lookup binding before they can serve as feedback companion controls. The synthetic simulator results show the intended assertions and the wrong-source risk. They leave task-specific source admission, field mappings, the calculation policy for any derived values, and replay qualification deferred.

## Wave 60 isolated native outcome

The new effect suite sends two summaries. The negative changes only the second recipient to the first manager and is still accepted. The two recipient-and-role pairings and the older sent message have independent checks. It does not resolve the actual manager mapping, population completeness or cost provenance.
