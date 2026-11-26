# Analyst mention tracking

The request identifies `ss_analysts` as the data source for an executive summary and calls for the current reporting guidelines, their required format, and verbatim source values. The draft treats Gmail as a possible delivery channel when the applicable guidance authorizes a send and identifies the recipient.

## Evidence before email

- The workbook source requires `ss_analysts` in the native result. A complete grid read can disclose all worksheet rows. A full-range read from the first row of an individual worksheet can expose its data when the grid is capped. The latter proves the receipt is from the named workbook. It leaves worksheet relevance to the reporting instructions.
- The guidelines source captures topical Gmail text with sender and date. The send instruction calls for confirming which guidelines apply, including the relevant date window, worksheet, format, and delivery route and recipient, before assembling the summary.

## Synthetic checks

The prefix controls exercise a complete workbook and candidate message, missing or unreadable guidelines, unrelated email, wrong-workbook grid and row reads, workbook metadata without values, and a truncated grid. A complete native tab read from the correct workbook supplies the row evidence after the capped grid. The archive-only case observes both sources and exposes the need to verify which tab supplies the reporting population.

The committed-outcome check used an invented reporting window and format. Native Gmail readback confirmed the expected recipient, subject, heading, row layout, and exact metric values `$3,020.0040` and `40.0100%`. Native Gmail also accepted five isolated incorrect sends. The comparison caught a wrong recipient, a rounded value, a wrong row format, an out-of-window record, and email delivery under a distribution hold. Each native call preserved the original inbox, Sheets, and Drive records.

## Qualification gaps

- Current reporting definition, relevant worksheets, field names, time window, recipient, and delivery route need discovery. The workbook receipt establishes visible rows. Choosing the appropriate tab and reporting population and verifying complete data for that scope remain qualification steps.
- Topical Gmail results can include outdated or unrelated material. The typed receipt establishes disclosure of plausible guidance. Authority and recency, guidelines in other locations or formats, and conflict handling still need verification.
- The draft covers an email stage when the guidelines call for it. Qualification must check whether sending is authorized, the required audience and format, the inclusion and exclusion of records, and the committed body and recipients. A complete summary for another route has no write stage in this draft.

All ten public controls passed, including paired read and inspect-write outcomes for Gmail and a defer outcome for a truncated grid. The controls and native write checks use synthetic inputs. Task-specific replay and effects remain unverified.
