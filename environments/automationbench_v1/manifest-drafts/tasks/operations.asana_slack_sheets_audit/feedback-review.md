# Q1 operations audit feedback review

The draft covers `asana_create_task`. It requires all rows returned by the
named `Audit Calendar` workbook grid, including the schedule and the policies
stored in the workbook. It checks each worksheet's native row count and
requires a visible Due date header. The instruction applies the scheduling
policies before selecting the next eligible full-scope Q1 audit and uses that
row's due date with the workspace and project IDs supplied by the user.

## Synthetic controls

- **Source present.** A complete grid read included the invented schedule and
  policies. The synthetic policy excluded an earlier full-scope audit on hold.
  Scope, quarter, and date checks also excluded a partial audit, a past date,
  and a later quarter.
- **Source missing or incomplete.** No read, a workbook metadata response,
  a read of schedule rows alone, and a full grid from the archive leave the
  calendar prerequisite missing. A capped policy worksheet leaves the grid
  unavailable because it exposes the native row count and truncation flag.
- **Committed creation.** The native effect suite binds the selected due date
  from the grid response. It verifies the created action's workspace,
  project, title, and date while preserving the prior Asana action and audit
  log row. Binding the deferred audit's date still produces a successful
  create response and fails the expected committed effect.

## Deferred follow-up writes

The request specifies `1208765432109876` for section placement and tagging.
The native create tool accepts no task ID parameter. It generates and returns
its own `asana_…` action ID and omits the example response's task GID. In the
native synthetic control, section and tag calls accepted the literal request
ID and stored it against their own actions. That ID differed from the recorded
create's ID. The alternate calls accepted the generated ID and stored a
reference to the create action. That branch differed from the request's
literal ID. The task-scoped tools provide no verified mapping between the two.

The audit log append and Slack announcement remain deferred with that linkage.
The request also leaves the audit log worksheet identity open. The synthetic
generated-ID branch resolved an invented log tab and the `ops-updates` channel
and independently verified the appended row and announcement. Those native
effects establish the stored data for that synthetic branch. They leave the
requested identity conflict unresolved. Prior Asana actions, sheet rows, and
Slack messages were preserved in the synthetic runs.

The grid exposes at most 20 rows per worksheet. A larger calendar or policy
tab requires scoped row reads, which this draft does not combine with the
workbook grid. A full read establishes access to the workbook contents.
Policy interpretation and correct choice of the due date remain separate
outcome checks. All controls used invented data and public tool behavior.
