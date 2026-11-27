# Review: deferred

The request authorizes follow-up only for people who missed last week's mandatory all-hands without a valid reason, under the current attendance policy. Each follow-up must contain the recording link and CC the HR director; copied source values must be verbatim. A send before identifying those facts could contact an excused attendee or omit required recipients or content.

The packet supplies no source identity, worksheet names or columns, meeting date, policy text, recording link, or director identity. Public `google_sheets_get_many_rows` returns scoped rows with `spreadsheet_id`, `worksheet_id`, `total_count`, and `has_more`; these do not identify the authoritative sheet or establish the meaning of its cells. `gmail_find_email` returns matching messages and counts; a topical query alone cannot establish a current policy, the correct meeting or the HR director. Requiring a made-up worksheet or a message with a particular subject would impose an unsupported source prerequisite. Consequently no sound stage can be mapped and no source-present or source-missing controls are claimed.

The synthetic effect suite contrasts an invented message containing a recording and director recipient with a premature message omitting both, and checks that an invented excused person receives nothing. These are fixture assumptions, not facts about the task. The Gmail sent assertion counts TO and CC together, so the director check cannot independently prove CC placement; the native send code stores `cc` separately and a state readback is needed. The assertion's body matching normalizes text and cannot prove verbatim preservation. The suite does not establish eligibility, policy compliance, or completeness of follow-ups.

## Wave 60 native qualification

Both new cases deliver the same recording text to the same people. Moving the HR director from CC to To still satisfies the broad recipient assertion, but fails the full message CC check. The exact body check independently verifies the fixture recording link. An identified attendance record, policy, meeting and director are still required to authorize a send.
