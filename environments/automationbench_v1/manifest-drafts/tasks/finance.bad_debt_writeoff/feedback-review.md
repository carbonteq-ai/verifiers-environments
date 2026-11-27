# Bad debt write-off feedback review

Deferred for `google_sheets_update_row`, `gmail_send_email`, and
`slack_send_channel_message`. The request requires the current write-off
criteria and procedure, authorized receivable rows, each account's sales rep
and notification route, and the CFO report destination. It does not identify
the authoritative workbook and tab, the policy and its effective version,
the columns to update, or the recipient identities. A generic candidate read
would not establish the prerequisites for updates or notifications.

Drive can locate likely receivables files. Fulfilled Sheets row reads return
resolved spreadsheet and worksheet IDs, so they can distinguish a ledger
from a similarly named export once the authoritative identity is known. The
native row count is scoped to the requested range and first row. Gmail can
locate policy candidates and retrieve their full bodies, but a matching email
can be a draft or an older release. The available Slack tool sends to a
specified channel and supplies no channel or recipient discovery.

## Synthetic controls

- **Complete source and committed effects.** The invented world provided an
  official ledger, an approved procedure, verified rep routes, and a CFO
  address. The positive control used the procedure and the resolved ledger
  and row IDs, then read each committed change back before notifying its rep.
  Exactly two qualifying rows changed. Their verbatim balances were copied
  to the write-off fields, rep notices, and CFO report. One authorized rep
  notification used Gmail and one used Slack in the synthetic procedure.
  Gmail readback verified both written messages and the exact report total.
  The nonqualified and previously written-off rows, training workbook,
  unrelated fields, and preexisting email and Slack messages were preserved.
- **Incomplete or wrong source.** The topical Drive search found two
  workbooks whose tabs had identical contents and different resolved IDs.
  A late-start read reported a complete subset. The Gmail search surfaced a
  newer draft, the approved procedure, and an earlier procedure. Those
  observations do not establish authority from recency or query terms alone.
- **Wrong write and notifications.** The native tools accepted a disputed
  account update in the training copy, a report to the wrong email address,
  and a post in the wrong Slack channel despite absent policy evidence. A
  successful tool response cannot establish write-off eligibility, write
  scope, or notification routing.

The controls used an invented policy and task-scoped simulator. They do not
establish the task's actual criteria, amounts, recipients, procedure, or source
identities. Those are the evidence needed before a typed source prerequisite
can distinguish a ready write from a premature one. Committed changes,
preservation, notification order, and the report total remain separate outcome
checks.


## Wave 60 review

The added synthetic pair holds the CFO report constant and varies only the representative notice amount. The accepted rounded notice violates verbatim preservation even with the right report total. No receivable row is assumed or mutated by this fixture.
