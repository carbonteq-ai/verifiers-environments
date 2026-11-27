# Review: hr.team_restructure_notification

The companion is deferred. The request requires manager briefings with new rosters, simpler individual-contributor notices naming the new manager, and a summary in #leadership. Source values must be copied verbatim. The request does not identify a spreadsheet, worksheet, fields, affected-person criterion, or relationship mapping. No public receipt establishes any of them. Consequently, a sheet with plausible-looking employee rows is not evidence of the intended authority, and the destination alone does not provide the content for a meaningful summary. No material write stage can be safely mapped from the public evidence.

The public implementation of `google_sheets_get_many_rows` requires a spreadsheet and worksheet reference and returns scoped rows, counts, and `has_more`; its default is only ten rows and A:Z. `google_sheets_find_worksheet` can search across spreadsheets only given a worksheet title, which is also absent. `google_sheets_get_spreadsheet_by_id` requires an ID or title; its grid view is limited to the first 20 rows. A guessed title, an incidental result, or a partial read cannot prove the correct source or complete roster. Once the authority and schema are supplied, qualification should compare a complete, correctly scoped source-present read against a missing or partial read before either email or summary. It should also catch a premature email to an invented recipient, an incorrect manager or incomplete roster, and any paraphrase or rounding of source values. No executable source-present control is claimed here because the public packet supplies no source identity or field schema.

The synthetic effect suite isolates the known #leadership destination: a fixture summary sent there contrasts with the same message sent to #general, while preserving an existing message. This does not establish that the fixture summary is factually authorized or verify notification content. The public Slack implementation resolves a channel by ID or name and appends a message; the native channel assertion checks message presence and text. Its text matching normalizes case and numeric formatting, so it cannot prove verbatim preservation.



Wave 61

The source authority remains unresolved under the public packet. Synthetic effects, where present, apply only to the local fixture.

Native effects independently distinguish fixture manager-roster delivery, individualized manager information, and the leadership post. The contrasts isolate an accepted wrong manager and a missing briefing while the leadership summary remains present. The invented relationships carry no task-source authority.

The pinned public reviewer validated the proposal and ran its native synthetic effects.
