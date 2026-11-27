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

## Revision: fixed task destination and name

The request explicitly fixes the create call's workspace, project, and name. The draft now checks all three arguments. With the same complete calendar receipt, the correct proposal matches; a proposal using `proj_other` is a mismatch and should be corrected to `proj_compliance`. The native suite pairs those calls from the same initial world and checks the intended create, absence of a wrong-project create, and protected prior records independently. The correct case expects every check to pass; the wrong-project case fails both the intended-create and absence checks. The wrong-date case and all prior source controls remain. Selecting the due date from policy remains prose-guided rather than a structured binding because the policy schema and selection rules are not fixed by the public request.

The JSON files were syntax-checked locally. The public controls and native effect runner could not be run here: the `abce` package is not installed in this environment. The wrong-project acceptance and effect expectations therefore remain untested assumptions for the integrator's simulator gate.

The effect contrast was revised to express the wrong-project check as an absence assertion. Its initial expectation is true, and the wrong-project case expects it to fail. The simulator gate remains untested locally.

## Wave 62 public checks

The new section writer checks the request’s explicit workspace, project, section and task ID. Identical calendar evidence and native create histories are paired with a Q1 placement and a wrong-section placement. The primary native suite preserves the broad absence of any section action in the original cases and checks that the wrong destination stays untouched. The companion suite at section-native-controls/feedback-effects.json checks the exact section action in the native ledger. Either simulator action can be recorded, and neither check binds the placement to the accepted create receipt’s identity. Tagging, log insertion, and Slack notification remain open.
