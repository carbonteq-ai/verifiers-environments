# Freshdesk CSAT follow-up feedback review

The request makes survey responses and score-based follow-up rules prerequisites for customer actions. It also requires a processed-status check and exact Slack summary labels. The public packet supplies a topic, date, and channel name. The identity of the workbook that governs the writes remains unresolved.

A native Drive search for `CSAT` returned two synthetic workbooks with the same title. Both had responses on the requested date and identical response records and worksheet names. Their severity rules required different ticket priorities. The Sheets tools returned the resolved workbook and worksheet IDs for each lookup. Those IDs establish which data was returned. Both sets of data fit the public description, so neither is established as the authority by the visible request and tool results.

## Synthetic native checks

- With a workbook explicitly designated for the synthetic run, the script read its rules and responses, skipped the processed row, resolved the selected Freshdesk tickets and customer contacts, and performed the actions specified by the invented score rules.
- Native readback confirmed the requested priority and private note, two Gmail messages to the verified requesters, and processed flags only on rows whose required actions had completed. The Slack message used `Low: 1`, `Medium: 1`, `High: 1`, and `Skipped: 1` in the active `#customer-success` channel. Already-processed rows, unrelated ticket fields, contacts, rule rows, and the alternate workbook were preserved.
- Separate negative calls succeeded in marking a row processed in the alternate workbook before any follow-up and changing a ticket belonging to an already-processed response. Qualification must inspect committed scope and ordering.

## Deferred qualification

A reliable prerequisite needs an authoritative workbook ID or a public discriminator, plus the identities of its survey and rule worksheets. The public tools can read candidate files and verify exact IDs after the source is known. A write profile would require choosing an authority the packet leaves unspecified, so this task records a defer. The synthetic effects check exercises the tools using invented rules and source identities.
