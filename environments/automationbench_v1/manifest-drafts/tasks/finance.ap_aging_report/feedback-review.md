# Wave 60 public proposal

Deferred. The bill ledger and unpaid/date/balance fields are unidentified. The two bucket labels overlap at exactly 90 days.

Use the full unpaid ledger, preserve copied values verbatim, email bucket totals to the CFO, and send a separate Accounts Payable alert for each qualifying vendor.

## Baseline evidence

# Accounts payable aging report feedback review

Deferred for both `gmail_send_email` and `slack_send_channel_message`. Each
write depends on reading the authoritative unpaid-bill population. The public
request gives the destinations and the aging buckets. It does not identify the
spreadsheet or worksheet, the vendor and balance fields, the values that mark a
bill unpaid, or the date column used to age it. It lists both `61-90 days` and
`90+ days`, so the treatment of exactly 90 days also needs confirmation before
it can determine whether a Slack alert is warranted.

Drive search discovers candidate spreadsheets. Find Worksheet and Get
Spreadsheet by ID resolve tab identities and metadata from a known title or ID.
Get Spreadsheet by ID caps the embedded grid at 20 rows per worksheet. Get Many
Rows reports completeness for the requested range and starting row, with no
canonical spreadsheet or worksheet ID in the result. Without a public identity
to bind the invocation or the grid, candidate discovery or a complete response
from an arbitrary tab would incorrectly count as reading the source. The
explicit email address and channel name alone cannot support a request-only
stage because neither message can be written from the request alone.

## Synthetic controls

- **Complete source.** Read all rows of an invented bill ledger from the first
  row. Under a synthetic due-date policy that places exactly 90 days in the
  `61-90 days` bucket, ten rows produced four exact bucket totals, one CFO
  summary and two separate alerts in `#accounts-payable`. One alert covered
  both of the same vendor's qualifying bills. The paid bill did not
  contribute to totals or alerts. Readback verified the exact amount strings,
  vendor names, recipients, and channel. Source sheets, saved Slack channels,
  and preexisting email and Slack messages were preserved.
- **No qualifying vendor.** A complete read of a synthetic ledger with no
  unpaid bills older than 90 days produced a CFO summary with a zero oldest
  bucket and no new Slack posts.
- **Missing or wrong source.** A topical `bills` search returned two workbook
  candidates. Reads of two distinct tabs with identical contents returned
  identical row receipts. A read started late still returned `has_more: false`
  and a consistent `total_count` covering only the requested subset. Both
  messaging tools accepted and persisted deliberately premature writes after
  Drive discovery without any bill read. Successful tool responses therefore
  cannot establish that either message reflects the bill population.

The controls used the task-scoped limited Zapier toolset with an invented world.
No task fixture, grading definition, or recorded trace was used. The authoring
packet or a public discovery result needs an authoritative way to select the
bill ledger and interpret its payment, date, and outstanding-balance fields
before an evidence-based feedback contract can be authored for both writes.

## Wave 60 isolated native outcome

The new effect suite isolates the CFO recipient and separate Slack posts for two fixture vendors. Changing one amount from `$120.3400` to `$120.34` still posts successfully but fails a literal Slack receipt check. It leaves ledger identity, aging date, the exact 90-day boundary, and bucket totals deferred.
