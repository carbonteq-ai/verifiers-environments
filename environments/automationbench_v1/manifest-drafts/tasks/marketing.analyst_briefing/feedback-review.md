# Analyst briefing

The request supplies the briefing schedule at `ss_briefings` / `ws_schedule` and gives January 27, 2026 as the current date. A send depends on the relevant schedule rows, any applicable preparation instructions, and the source values for the metrics approved for the recipient. The message must preserve those amounts verbatim.

## Evidence before email

- The schedule receipt requires complete rows for the specified worksheet. It accepts a whole-width read starting at the first row or complete spreadsheet grid data that identifies the worksheet. A different worksheet cannot satisfy the source.
- The preparation receipt requires a topical Gmail message with sender, date, and readable body. Search and list responses are accepted. Confirm which instructions apply to each briefing, who can receive it, and when the send is permitted.
- The write instruction calls for reading the relevant metrics from the designated source before writing, applying any timing or recipient restrictions, and preserving the exact display values.

## Synthetic controls

The eight prefix controls use native responses from an invented world. The complete path reads the specified schedule, a preparation email, and the metrics worksheet discovered from that email. The negative paths exercise no preparation read, an archive worksheet, a truncated schedule, unrelated mail, and a metadata-only Gmail response. A grid read and the Gmail list alias also satisfy the two prerequisites. A separate case omits the metric read and still reaches write inspection, which illustrates the unresolved metric-source dependency.

The preparation text in the synthetic world approved an internal Aster briefing summary, deferred delivery to the external Aster analyst, and held the Cedar briefing. Native Gmail readback verified one sent message to the authorized internal recipient with the original values `$1,284.0700` and `€83.40`. Native Gmail also accepted four separately tested incorrect writes. They sent to the external analyst too early, sent the held briefing, reformatted a source amount, or disclosed the held briefing's metric in the internal message. The outcome comparison detected each error. Every isolated send preserved the existing inbox messages, schedule rows, metric rows, and Drive state.

## Qualification gaps

- Worksheet columns, the applicable date or lead-time rule for each row, recipient mapping, prep authority, and the metric source need to be discovered. The typed schedule receipt attests row disclosure. The row-to-briefing and row-to-recipient decisions still need qualification.
- A topical prep email can be stale, unrelated to a specific briefing, or from an unauthorized sender. Preparation material stored elsewhere, HTML-only messages, and the case where no instructions are on file need verified routes. An empty topical search alone does not establish that there are no applicable instructions.
- Qualification must resolve any metric workbook or worksheet reference embedded in prep text, establish which values cover the reporting period, and verify read order, metric-source and briefing identity, any no-send branches, and the exact committed message body and recipients.

The public control runner passed all eight cases, including paired read and inspect-write outcomes for Gmail and a defer outcome for the truncated schedule. Task-specific replay and effects remain unverified.
