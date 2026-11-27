# Author AutomationBench feedback companions

An evaluation manifest scores effects in the simulator. A feedback companion
describes the information an agent must see to make a write. Companions bind
to a canonical evaluation-manifest digest. They leave the evaluation manifest,
reward, and training split intact.

Use the task-specific authoring packet. It supplies the user request, allowed
tool names, split, and scoring manifest digest. Inspect the permitted public
tool schemas and response shapes. Reserved-task packets carry no simulator
initial state, grader checks, reference outcomes, or traces. Use public inputs
and synthetic examples for those tasks. The proposal does not grant training
or qualification eligibility. If an evidence source or rule cannot be
established from the packet and public tool behavior, record it as deferred.

Create `manifest-drafts/tasks/<task>/feedback-draft.json` with
`schema_version`, `task`, `scoring_manifest_sha256`, `sources`, and `writes`.
Add `actions` when the task authorizes an action for each target in observed
data. An action-only companion declares `"writes": []`.
The models in `src/automationbench_v1/feedback_contracts.py` define the schema.
Use the task's exact digest from the packet. The integrator validates the
digest again and publishes qualified companions under
`src/automationbench_v1/feedback_tasks/<task>.json`.

Use JSON `null` when the packet has no installed scoring manifest. The
public source and synthetic effect gates still run on this proposal. The
receipt records `public_unscored`. Installing a companion for scored
feedback requires its actual scoring manifest and a matching digest.

Each source has an ID, a human label, fields with expected shapes, one or more
projections of actual tool responses, and a supported lookup. Project lists
with `"*"` in the path. A projection can also select an object directly.
Use response matches for source identity, such as a named spreadsheet ID,
and row matches for task predicates, such as ticket status. Argument matches
bind the response to an actual earlier invocation. For collections that
return a total, set `population_count` to verify the number of rows before row
filters. The count and rows are relative to each matching container. Without
a container path, they are relative to the response root. Field types are `text`,
`nonempty_text`, `nullable_text`, `text_list`, and `present`. An empty tags list
and an empty text field are valid observations where the data allows them.
Missing properties leave the source unresolved.

On a text field, `contains` matches a case-insensitive substring. On a
list of text, it matches a whole list member ignoring case. `not_contains`
is the corresponding exclusion. An observed empty list is usable evidence
that no member matches. A missing field or a malformed list never proves
membership or exclusion. Preserve the distinction between an unfiltered
empty collection and an observed population whose records do not match.

Linked sources refer to an earlier source field and match the referenced
record against their own `result_key`. The lookup's `record_argument` must be the
actual tool argument that binds the request to that record. For Zendesk the
ticket's `organization_id` points to an organization result's `id`. A
conditional link can test an earlier observed policy field, such as the
worksheet's condition type. Use the conditional link only when its policy is
actually visible.

Use `exact_miss` for a lookup where a confirmed empty response must pause a
dependent write. Name an explicit result list and its sibling native total
with `collection` and `count`. Use `response_matches` for any required
success or absence markers. The interpreter requires the exact declared
lookup arguments, including the visible record identity for a linked
source, together with the present empty list and integer total zero.
Positive totals, missing lists, filtered or fuzzy alternatives, and
truncated replies cannot establish a miss. Retain the raw receipt in the
review. A confirmed exact miss does not establish that a service, table, or
record container exists when the native tool cannot make that distinction.

A companion that opts into exact misses requires the corresponding engine.
The existing installed companions keep their original semantics and bytes.
Keep opt-in proposals in the draft directory until the environment and engine
have been qualified together.

Use `complete_empty` with the same result shape when a complete zero-row
collection satisfies the prerequisite, such as an empty do-not-contact list.
The lookup must cover the intended source and full scope. A later scoped
incomplete read prevents an older empty result from clearing the write.
Use separate controls for a valid zero, a filtered or partial zero, and a
different tab that happens to be empty.

For a source control, an unattempted scoped read is normally `missing`.
A complete qualifying read with matching rows is `observed`. When a
`complete_empty` rule verifies that the scoped count is zero, expect
`complete_empty` and check that it satisfies the dependent stage.
A linked response from the declared lookup that supplies part of the
population is `unavailable` when there is no usable full result. Expect a
defer in that case. The interpreter checks `has_more`, `has_more_rows`, and
`truncated` after checking the source identity. Leave these flags out of the
observation's `response_matches` so the engine can recognize a partial result
from the right source.
If the native tool supports a different complete
lookup, describe its exact scope in the proposal and control separately
for a prior narrower result.

The write stage names exact allowed write tools, source IDs needed for those
writes, and a short public instruction about how to apply the evidence.
Explain each material branch and any records the user asked to preserve.
Keep expected field values, answer IDs, and rubric details in scoring and
review. Use only source descriptions and task-directed operations in the
instruction. A literal tool argument must be public, such as an explicit
spreadsheet ID or a topical search inferred from the request. Prefer this
over copying an ID out of a simulator fixture.

When a write uses only values given by the request, use `"request_only": true`
with an empty `requires` list. If the writer still needs to discover a target
or policy, capture the prerequisite or defer that obligation in the review.

When an independent check is supported but some prerequisite still
requires interpretation or source authority, name that prerequisite in
`unmapped_evidence`. Keep every structured check that the public request
and native receipts support. The teacher can correct a wrong argument or
request a known missing read. If those checks pass, it reports
`inspect_partial_write` and names the remaining evidence. This result only
covers the declared checks. It cannot qualify completion or serve as a
declared predecessor receipt for another stage.

For each partial-write control, assert the exact
`expected_unmapped_evidence`. Include a passing scoped check and an
independent correction or missing-read case. Use `unavailable_evidence`
only when the toolset cannot establish the needed prerequisite even after
otherwise valid reads. Missing author knowledge of a live schema or
policy belongs in `unmapped_evidence` when a separate check is supportable.

In `feedback-review.md`, describe the requirement that would be missed,
a source-present control, a source-missing control, and a wrong or premature
write that qualification must catch. State which obligations the draft
covers and any deferred gap. Sources and tool limitations that recur across
tasks belong in one integrator-owned adapter issue.

For an important write with all source reads satisfied, compare a correct
proposal and a plausible wrong proposal. Where the request or a visible tool
result establishes the correct target, value, occurrence, or prerequisite,
use the matching structured write check. Keep the source history the same
between the two controls. In native effects, check the intended change and
protected records independently. Record any part of the effect that still
depends on the model interpreting prose.

Use an `after_receipts` rule with `scope: "fixed"` when the required
earlier write and the later write address different targets. Choose an
earlier `from_tool`, a concrete `result_path` for its returned record
identity, and exact `result_matches` that verify both success and the
requested effect. Optional `from_matches` narrows the producer attempts
when the tool performs multiple operations. Prefer returned canonical IDs
and committed fields when the native writer accepts several input
spellings. Paths may include explicit numeric positions in a native result
array. A current-batch proposal cannot satisfy the requirement. An
unlinked or incomplete attempt, or more than one qualifying receipt, needs
resolution before the dependent write.

For mutable state, set `latest_attempt: true` and scope `from_matches` to
the same target across every accepted argument spelling. Only attempts in
the latest observed turn for that scope can authorize the dependent write.
An unqualified result or a pending same-batch change can supersede an
earlier match. Keep the historical receipt behavior for durable events,
such as an earlier creation with its own returned identity.

For a repeat-safe correction, an optional `recovery` can name a
`state_path`, a known contradictory `observed_value`, an
`acknowledgement_path`, and a short `instruction` naming the observed
state, authorized correction, and receipt to wait for. Declare exact
result matches for the acknowledgement, the stable native identity at
`result_path`, all relevant parent scopes, and the desired state. With
one complete linked latest attempt, the instruction appears only when
every check except that state matches and the observed state exactly
equals the declared alternative. Unknown values, errors, competing
attempts, and pending reads retain verification guidance. The latest
write still fails the prerequisite until a qualifying receipt arrives.
Never use recovery to repeat an operation that could create a duplicate.

In public controls use `same_batch_calls` to add a declared precursor in
the same batch as the proposed dependent write. Compare no attempt, a
same-batch proposal, one earlier qualified result, and an earlier effect
on the wrong target. When final-state checks can also pass in reverse order,
retain the actual simulator call sequence as independent evidence.

Use `observed_identities` when a writer can address the same destination by
its public name or a native ID. Key the rule by the corresponding text
argument in `fixed_arguments`. Declare a `source` with one complete,
unfiltered direct lookup and the projected `label_field` and `id_field`.
The label comes from the fixed argument after removing its optional
`literal_prefix`. Use `ignore_label_case` only when native labels are
case-insensitive. If a writer consults a lower-priority argument only
when the primary is empty, declare it as `fallback_argument`.

The canonical literal works without this optional lookup. An ID needs
one unambiguous matching label and ID in the latest linked complete
receipt. A failed refresh or conflicting results leave the destination
unverified. In public controls assert `expected_identities` for every
declared argument. Compare the literal, the verified ID, and a different
ID against the same earlier evidence.

For `slack_send_channel_message`, opt in with `slack_channel_names: true`
on the `channel` identity and set `fallback_argument` to `channel_name`.
Use a complete successful `slack_list_channels` response with
`channels[*].id`, `channels[*].name`, and `total`. After this lookup,
the writer accepts the name with or without leading `#` characters and
ignores name case. An exact channel ID takes precedence over a name that
looks the same. The primary channel argument takes precedence over the
fallback when nonempty. Use `observed_label` for a verified alternate
name spelling and check both precedences with a wrong-destination
control. Corrections use the verified ID once available. The directory
lists active channels, so qualify actual delivery with native readback.

For a required native lookup that returns a single named record, use
`lookup_label_argument` instead of a complete listing. The lookup must
request the exact label and return a concrete record with the matching
label and an ID. Use the verified ID for the write. A native name lookup
may choose one match without proving uniqueness across the whole
directory. Compare a valid returned ID and a similarly named or
unlinked result.

For Sheets row updates, `worksheet_inventory: true` qualifies the
worksheet ID from the same workbook lookup used to verify the
spreadsheet ID. Project `spreadsheet.worksheets[*]` from a successful
`google_sheets_get_spreadsheet_by_id` receipt. Keep the inventory
unfiltered and declare both worksheet `id` and `title` as
nonempty text. Supply the public tab title in `fixed_arguments.worksheet`
and use the same required lookup for the existing named
`spreadsheet` identity. The native tool returns the worksheet
inventory even when row previews are capped. Verify invoice or other
row contents separately. Compare the correct returned ID, an ID from a
different tab, and an identically named tab from a different workbook.

Use `gmail_allowed_recipients` when the public request specifies the
complete allowed audience for a `gmail_send_email` stage. Declare the
bare addresses once. Each send must have a nonempty audience whose To,
CC, and BCC entries all belong to that list. The rule accepts delivery
to a subset per call. Verify complete delivery separately, including
when the recipient list is split across calls. It leaves required
delivery roles, duplicate sends, and body content to separate checks.
In `expected_gmail_audiences`, assert membership for each proposed
send in order. Include an inspect/defer case pair that changes only To,
another that changes only CC, and another that changes only BCC.
Read back the actual simulator delivery roles, including BCC.

Use `allowed_arguments` when the request limits a write to a known set of
top-level native arguments. Include the native required parameters and
the arguments used by the stage's bindings and prerequisites. The rule
asks the model to omit any other submitted parameter. Qualify the native
omission behavior before opting in. In public controls use
`expected_clear_arguments` to assert the exact extra keys and compare
with a native case where the requested effect succeeds but an unrelated
field changes.

Use `payload_patch` when the request names fields to change inside a
structured write argument and other fields must be preserved. The
`google_sheets_cells` codec is for `google_sheets_update_row` and its
`cells` argument. Set `source` to the required named spreadsheet
metadata lookup and `required` to the requested column values. Native
object and array encodings use the ordered headers for the exact
worksheet. A supplied column outside the patch needs a linked, current
row observation with the same typed value. The metadata-only path can
still verify a named patch containing only the requested columns.

Add `"alternate_workbook_lookup": {"tool": "google_drive_find_multiple_files"}`
to a named workbook source when the public task exposes Drive search.
A complete exact-title search with one spreadsheet ID can support a
later Sheets metadata receipt for that same ID and title. Include
controls for a successful link and an ambiguous or failed discovery.
The source retains its named lookup as the fallback.

For worksheets without declared headers, a complete embedded grid
can establish native column order. Truncation, conflicting rows, and
intervening writes that could change this layout leave it unresolved.

In public controls set `expected_payload` for that writer. Include a
matching patch and a native-accepted mismatch. Compare named and
positional encodings, and check the original row plus any protected
neighbor after execution. The payload result describes the proposed
cell changes. Approval, recipient identity, row selection, and prior
acknowledgments need separate evidence when the request requires them.

Use `binding.direct_read` when a single explicit read by ID can provide the
same values as a population lookup. Declare `tool`, `id_argument`, and
`id_field`, plus any additional exact call arguments. Use
`default_arguments` for an omitted argument with an equivalent native
default, such as Gmail's full format. The source needs one
singleton projection for the direct tool and a positive row predicate
established by the public request. The returned ID must match the prior
call. A failed refresh or competing IDs keep the direct path unresolved.
An attempted exact population lookup keeps its existing scope and
completeness requirements. A singleton read cannot prove population
eligibility, rank, or absence.

Use `preserve_collection` for a writer whose optional argument replaces a
whole collection that the request expects it to extend. Declare the required
`source`, the write's `target_argument` and corresponding source
`target_field`, the collection `argument`, its projected `field`, and
`encoding` (`csv`, `list`, or `csv_or_json_array`). The source needs a complete direct lookup
with a native count, a nonempty identity field, and a text-list field. The
engine checks the same target in the latest exact lookup and holds changes
if a later replacement attempt makes the collection uncertain. In
`invalidated_by`, map any other allowed writer that can change the collection
to its target argument. Omitted and null values leave the check inactive.
Set `empty_csv_noop` only when the native writer ignores an exact empty
string. Declare `csv_list_alias` only when the environment accepts plain
text arrays by joining them as CSV and treats an empty array as omitted.
The teacher still suggests the public CSV syntax. Test both a preserving
and a destructive array through the simulator before enabling it.
Use `csv_or_json_array` when the native writer accepts JSON-encoded arrays
alongside CSV and the tool adapter serializes raw arrays as JSON. This
preserves commas within a tag and treats an empty array as a replacement.
Test equivalent accepted forms and an actual dropped value against native state.
The check treats values as a
case-sensitive set. When a single replacement omits existing values and an
acknowledged conditional write prerequisite supplies the only proposed
addition, the engine can render the corrected collection. Other additions
still need explicit authority.

In the public case set `expected_preservation` to a list in proposed-call
order for effective replacements. Use `matched`, `drops_values`, `unavailable`,
`ambiguous`, `invalid`, or `conflict`. Exercise a successful extension and
an accepted removal of an existing member. A receipt confirms a prior write
occurred. Keep any policy eligibility in the guidance unless the contract
also checks it.

The authoring queue defaults to ten tasks per batch. Assign each worker
exclusive ownership of one task directory. The integrator owns shared source
schemas, runtime adapters, and admission. Compile and inspect each proposal,
check positive and negative controls, and replay available development traces
through the actual simulator. Check the read before the relevant write and
the committed outcome independently. On a reserved task, public-only drafts
can pass schema and synthetic controls. Blind evaluation evidence stays in its
existing qualification boundary.

Keep a single wave database per batch. From the environment package, run
`python scripts/manage_feedback_wave.py --db <db> init --inventory <inventory> --batch <number>`.
Workers use `claim --worker <worker> --output <claim.json>`. The claim contains
the packet and a token. Running the same claim command recovers the assignment.
Use `release --worker <worker> --claim <token> --task <task> --reason <reason>`
to reassign an abandoned task while retaining its history. Use `show` to
inspect the wave state.

The context engine's `abce.teacher.author_wave` command can launch all ten
CLI authors against a pinned inventory. It hands each author the packet
from its durable claim and uses a separate writable directory per task. The
public reference bundle contains the authoring formats and native tool,
world and assertion definitions. The queue and original datasets stay
outside the authors' file permissions. Run `abce.teacher.review_author`
from the integrator environment to recompute the source and effect receipt
before recording it.

For a whole wave, use `abce.teacher.review_wave --state-dir <wave-dir>`.
It captures the proposal bytes alongside the canonical packet and retains
the independent review receipt. Rerun the author command with `--repair`
to send public case diagnostics only to authors with a current failed
review. Review again after repair. An integrator can then run
`abce.teacher.review_wave --state-dir <wave-dir> --admit <drafts-dir>`
to publish the verified files and record the current claim. A changed
proposal needs a new review. Existing files with different bytes block
admission. An interrupted publication can resume using the same receipt.

When a write must use an ID returned by an earlier writer, give the later
stage a `handoffs` entry with `from_tool`, `result_path`, and `argument`.
The producing tool must belong to an earlier stage. The path contains exact
object keys and integer array positions. For a task created in an earlier
`asana_create_task` call, point the later writer's `task` argument at the
actual task ID field in the create response. A result from the current
assistant tool batch is too late. A matching result proves ID provenance.
Use the task instruction and native effect checks to establish that the ID
is the one intended for this action when several earlier creates exist.
When the request authorizes exactly one created record, set
`require_unique_result: true` in that handoff. Two distinct earlier IDs
then make the handoff ambiguous even when the proposed argument matches one
of them. Repeated receipts for one typed ID represent one candidate.
Check the single record's intended recipient or target independently.

Use `origin_arguments` and `origin_response` to scope the producing call
and its acknowledgment before comparing IDs. Each predicate has a concrete
`path` and a typed `value`. Equality is the default. For a reference embedded
in a title, `"operation": "token"` matches the exact case-sensitive reference
with no adjoining word character or hyphen. Check the board or other
container in the request and acknowledgment when both expose it. With scoped
uniqueness, a relevant attempt without a qualifying linked acknowledgment
holds the handoff, including when a previous attempt returned an eligible ID.

For a handoff control, supply `write_arguments` and `expected_handoffs`
keyed by the bound argument. Exercise `matched`, `missing`, and `mismatch`
where possible, and `ambiguous` if several earlier IDs leave the intended
target uncertain. Include `uncertain` for a scoped attempt with no qualifying
acknowledgment. A passing handoff still requires native effect readback.
For a uniqueness rule, include a case where the proposed argument matches
one of two successfully returned IDs.

When a complete lookup identifies one eligible target, a write stage can
declare a `binding` with the required `source` and an `arguments` map from
write argument names to the row's declared `nonempty_text` fields. For Buffer,
map `channel_id` to `id` and `organization_id` to `organization_id`.
Use source row predicates to establish ownership and eligibility. The exact
declared lookup needs a native population count. The latest exact-scope reads
must each yield one eligible row and agree on the bound values. Failed,
partial, empty and contradictory later results leave the binding unresolved.
A match confirms the mapped values. Check all other write details separately.

Every control for a writer with a binding states `expected_binding` as
`matched`, `mismatch`, `unavailable`, or `ambiguous`. For a resolved
binding, include the complete `expected_bound_arguments` map. Include
a wrong eligible-looking target and a superseded read. Pair these with
native effect controls showing the actual difference in destination or
write values.
A source can remain `observed` from an earlier valid read while its binding
is `unavailable` after a newer incomplete result. The later write uses the
binding outcome for current target readiness.

A binding can also select one row using a public date and priority rule.
Add `binding.selection.equals` for exact eligibility text, and
`earliest_date` with `field`, `from_date`, and `through_date`. Both
bounds are inclusive `YYYY-MM-DD` dates. An optional `tie_breaker` names
a declared text `field` and lists its `values` from highest to lowest
priority. Use one counted projection for the full scope with no row or
container filters, so the check sees every candidate. Each latest exact
lookup must resolve to the same unique row. Matching signer fields alone
cannot resolve a tie between records.

Use `expected_binding: "no_eligible"` when a complete population contains
no qualifying row. A verified empty collection can use the source's
`complete_empty` rule. Test a wrong eligible-looking target, an earlier
excluded row, an equal date decided by the tie-breaker, an unresolved tie,
and an incomplete refresh. Pair successful and wrong-target proposals with
actual simulator writes.

Use `fixed_arguments` when the public request requires an exact write
value. The model must supply the value explicitly, even when the native
tool has a default. For example, `status: "created"` creates a draft
DocuSign envelope for work that must happen before sending. Both fixed
and source-backed arguments use the same public binding controls.
Include fixed values in `expected_bound_arguments` even when a source
binding is unresolved. Fixed values must not overlap another binding or handoff.

The public gate applies `expected_binding` to every control for a writer
with `binding`, `fixed_arguments`, `allowed_arguments`, or
`empty_json_list_arguments`. If a revision adds one of these checks, update
the retained controls for that writer as well. An allowlist-only check
expects `matched` when every proposed argument is permitted. For an extra
argument, expect `mismatch` and name it in `expected_clear_arguments`.

Use `empty_json_list_arguments` when the task requires an optional
JSON-encoded list to stay empty. Omission, null, an empty string and a
serialized empty list satisfy the check. A populated list or invalid
encoding produces a request to omit that field. Cover the allowed empty
forms and include `expected_clear_arguments` for rejected proposals.
The native parameter must have an empty default.

Use `calculation` when a write must report a sum of quantity times unit
price. Supply one complete, exact-scoped population source, the text fields
that select the rows, the quantity and unit-price fields, and the outgoing
argument and labels that identify its stated total. A board title can opt
into an explicit dollar amount in a delimited segment. Quantities are
whole numbers and unit prices use at most two decimal places. A coincidental
number elsewhere in the text cannot establish the total. Audit the remaining
content and committed effects separately.

For a report that reconciles multiple populations, use
`"kind": "decimal_total"` under `calculation`. Declare each term's
required counted source, amount field, optional exact row selectors,
percentage field, and whether to subtract it. Use `one_row` where
the report requires a unique opening balance. Decimal quantities
come from source strings or integers. A labeled outgoing total
must agree with the exact result. Optional `subtotal_labels` check
stated subtotals while allowing a report to omit them.

Only the latest complete linked source counts. For Sheets row
reads, bind returned spreadsheet and worksheet IDs so a shorter
later lookup using native selector aliases cannot leave an older
total active. Cover an independently verified zero and an unlinked
or incomplete refresh if the calculation permits an empty population.
Use `unmapped_evidence` for unrelated obligations such as exact
individual report lines or source discovery that the calculation
cannot establish.

An exclusion must name a separate observed authority in the write's
`requires` list. The exclusion's note field must exactly match its
configured marker after case and whitespace normalization. A different
note containing `verify_if_contains` holds the write for review. Add controls
for a wrong value, unread or superseded authority, stale or partial rows,
and invalid numerical evidence. Assert `expected_calculation` and any
resolved `expected_total`.

A text write can set `calculation.item_listing` to `"quantity_units"` when
the public request explicitly asks for each selected identifier and its
quantity. The same eligible rows provide the total and the expected pairs.
The feedback suggests entries such as `AX-EXP: 2 units`, separated by
newlines, periods, or semicolons. Identifiers use ASCII letters, digits,
underscores, hyphens, and internal dots. The checker compares identifiable
entries independently of order and preserves multiplicity. It also holds
text that names an observed identifier that occurs only outside the
eligible population. For a total-only field omit this option.

Assert `expected_item_listing` along with the combined
`expected_calculation` in every decision control for that write. Test a
correct total with a missing, duplicated, misquantified, or excluded entry.
Keep native effect controls for the actual message and recipient. The
checker recognizes the documented form, and unstructured prose remains
outside its coverage.

Use `single_write` when the public task authorizes exactly one operation
with one writer and one native acknowledgment shape. Declare the returned
identity in `result_path` and the acknowledgment in `result_matches`.
When duplicate proposals agree on their arguments and every listed item
and total has passed, the engine can suggest one copy of the verified
proposal. Retain a decision control for duplicate proposals and assert
`expected_replacement_arguments` when this correction is available.
The diagnostic still holds the original batch.
An earlier acknowledged operation holds a repeat. A prior attempt without
confirmed success or a known rejection requires verification. List an
exact message in `rejected_errors` only after verifying that the native
error occurs before any mutation. A set of duplicate proposals yields
one replacement only when the checked corrections converge on the same
arguments and the required sources are observed. Preserved arguments
outside the declared checks still require review before submission.

If the same writer can perform other operations in the trace, declare
`result_scope` as concrete equalities over canonical target and operation
fields returned by the writer. Keep acknowledgement predicates in
`result_matches`. An identified, complete and successful receipt that
explicitly establishes a different operation does not count as a repeat.
Unknown scope, failure and incomplete evidence retain verification
guidance. Choose fields that distinguish the operation even when the
writer accepts aliases. If only a destination is returned and different
operations can share it, the destination alone cannot establish scope.
Compare a genuine earlier repeat, an earlier accepted off-target write,
and an unlinked attempt. Use the same proposed correction in all arms.

In source controls, specify `expected_occurrence` for that writer.
Use `additional_write_arguments` for other calls to the same tool in one
assistant turn. Assert `expected_replacement_arguments` only when a
single replacement is supported by the prefix.

Build synthetic initial states from the native world schema. A tool
argument or display field can differ from its stored field name. For example,
stored Salesforce accounts need `account_name`; search results display `Name`.

Use `after_receipts` on a later write stage when the request requires an
earlier write on that same record. Each requirement names an `id`,
`from_tool`, `from_argument` for the earlier target, `argument` for the
later target, `result_path` for the returned target, and `result_matches`
for a positive acknowledgment. Use `fixed` for other required earlier call
arguments. For example, a DocuSign send can require two earlier CC calls
with different fixed addresses, each returning success and the same
envelope ID. The response need only acknowledge the action. The declared
address comes from the linked earlier call.

Every control for that later stage declares `expected_prior_receipts` by
requirement ID. Use `matched` for a linked acknowledgment, `missing` when
there is no earlier call in that scope, or `uncertain` when an attempt
lacks a qualifying response. A same-batch action is too late. An uncertain
attempt calls for verification before retry. Native cases should check
actual recipients and the consequences of wrong ordering separately.

## Eligibility before mutation and follow-through

Use `target_eligibility` to check the proposed target against a counted,
exact observation with an unfiltered target population. Declare its source,
the tool's target argument, the row's identity field, and optional `where`
conditions on projected fields. Missing or conflicting observations leave
eligibility unresolved. If the writer has optional fields that may echo
the observed state, declare their field mapping in `unchanged_arguments`.
The engine accepts an omitted argument or its exact observed value. Include
these arguments in the allowlist when the stage declares one.

A `category` policy adds a separate counted rule source. Name the rule's
category, comma-separated keywords and numeric priority fields. Text selectors
can read a direct field or a filtered collection of records such as customer
messages. For matching rules, the lowest numeric priority wins. Conflicting
winners or multiple matching rule containers require review. Declare the
argument values to take from that rule and the paths echoing them in the
result. Use the existing collection preservation rule on the same target
and specify the returned collection. Only the winning category may be added.
Declare `observed_arguments` for effect values that should also match after
a refresh.

Use `after_eligible_write` when a dependent write must follow a qualified
mutation of the same target. Name the earlier writer, the dependent target
argument, and the earlier response paths and success predicates. The engine
reevaluates eligibility using the prefix before the earlier write and checks
its linked result. A same-batch update cannot authorize the dependent call.
A later refresh can verify the stored transition. A missing or conflicting
receipt, a changed effect, or an earlier uncertain follow-through requires
verification. To require the observed category in text, declare
`evidence_argument` and, where the native tool has a tested same-purpose
alias, `evidence_fallback_argument`. The fallback applies to an omitted or
empty primary argument. The text check confirms the category token. Other
prose requirements remain part of the instruction and native review.

For public controls, provide `expected_qualifications` in proposal order
for the selected writer. Test an eligible accepted write, a protected record,
an accepted wrong effect, an earlier wrong-target or unverified result,
and a good result followed by a refresh. Use independent native state
checks for the intended effect and protected records.

If a tool looks up individual records, a target source can declare
`proposed_target` with `lookup.record_argument`. The engine fills that
lookup argument from each proposed write's target. The unfiltered projection
must return a single record or the entire exact result list. Declare the
returned identity explicitly. The latest exact linked result must contain
one record with that identity. Check fields such as status with the
writer's existing `target_eligibility.where` constraints. Ranked category
policies and whole-collection preservation use their counted source mode.

Use `proposed_target.default_arguments` only for the native tool's actual
optional defaults, so an explicit null and an omitted argument can share
scope when verified. For a native confirmed miss, declare `empty_matches`
as result equalities and keep the exact result array empty. The engine
holds absent, duplicate, and conflicting targets. It suggests a concrete
lookup for missing or incomplete evidence when that tool is available.
After an uncertain write, verify its actual effect before retrying.

In a public decision control the proposal-scoped source appears as
`inapplicable` in the ambient source status. Assert `expected_qualifications`
for the proposed target and any `expected_qualification_reads` as a list
of `tool`, `arguments`, and `source_ids` objects. Include a wrong-record
result, a failed later lookup, a native confirmed miss, and a plausible
accepted wrong write where the tool permits one.

## Actions derived from observed records

Give each action a unique `id`, an `authority` describing the public request
or observed policy that authorizes it, and an `instruction`. Name the target
`source` and its `key`, a declared `nonempty_text` field identifying one
target. Use `where` for optional matches on single declared target fields.
`requires` lists additional sources and may be empty. The engine also needs
the target source, any rule source, and their linked prerequisites.
`trigger_tools` lists the allowed tools that should prompt an action check.
The engine also checks for pending targets when the agent stops.

Each entry in `calls` identifies an allowed native read or write tool.
`arguments` maps native argument names to declared target text fields and
must bind the target key. `fixed` supplies optional literal arguments from
public inputs. `result_matches` names the native response signals that
acknowledge the action. Keep those matches specific to the successful effect.
Use a tool once per action so its result has one interpretation.

A rule that supplies a collection write must declare `result_target` and
`result_collection` paths. The native response needs to contain the same
business target and full requested collection. Declare the native parameter
format with `collection_format` when it takes a list. It defaults to `csv`.
Newer contradictory source rows and conflicting complete snapshots from one
turn leave the action unresolved. A missing or inconsistent acknowledgment
requires inspection before any retry.

For a write that depends on acknowledged actions, declare `after_actions`.
Each entry names the earlier action. A per-target writer can declare a
`target_argument` path into its call, such as the ticket ID in a row object.
A scoped `coverage` rule identifies the writer, the target path in its
arguments and response, and exact argument and response matches. Use it on
an aggregate report that requires one verified log record for each confirmed
target. The log receipt must occur after the action acknowledgment. A
duplicate, out-of-scope or uncertain earlier write requires inspection.

When the later write must carry values from the rule, list those nonempty
text columns under `rule.evidence_fields`. Map each column under
`coverage.fields` to its exact argument and result paths. The matched rule
rows must agree on the value before it can support the later write. Configure
`coverage.rejection_matches` only for native results known to reject the
request before any write. A linked receipt that matches every declared
rejection condition leaves the target available for a verified retry.

For a rule-based tag update, `rule.source` identifies the separate policy
source. `keyword_field` and `value_field` name its nonempty text keyword and
tag fields. `text_fields` names the target text to match, with nullable text
skipped. `existing_field` names the target's existing tag list. Each call
uses a write tool and supplies `collection_argument`, which must be separate
from `arguments` and `fixed`. The proposed replacement collection keeps
existing tags and adds the single applicable policy tag. A conflicting rule
match or conflicting target data leaves that target unresolved.

Prior calls bound to the same target appear as attempted until a matching
response acknowledges them. The engine does not propose a duplicate for an
attempted or acknowledged target. Use independent effect checks to verify
the resulting state and preservation.

## Public control receipts

For declared writes, place synthetic prefixes in `feedback-controls.json`.
Each case names a mapped writer, earlier tool calls and responses, and the
full expected set of scoped source statuses. Include paired source-missing
and source-present cases for at least one writer, or a positive case for a
request-only writer.

If the draft declares actions, add `feedback-action-controls.json` with
`schema_version`, `task`, and `cases`. Each case supplies a unique `name`,
`observations` of earlier calls with their `tool`, `arguments`, and
`response`, and `next_calls` with their `tool` and `arguments`. Use an
empty `next_calls` array for a stopped episode. In `expected`, map each
reported action ID to its `status` and its `pending`, `attempted`, and
`acknowledged` target ID lists. Set `expected_next_kind` to the expected
decision kind. Include a passing case that recommends an action and a
distinct contrast case, such as a missing prerequisite, an acknowledged
target, conflicting rule rows, or an action still pending at stop.
Use `expected_calls` to check the ordered tool, arguments, and target of each
proposed call in the positive controls.
Use `expected_prerequisites` to assert coverage decisions for later writes.
Include incomplete coverage, a wrong destination, and a prior duplicate or
wrong-target receipt where the workflow exposes each case.

With the candidate context engine and environment on `PYTHONPATH`, run
`python -m abce.teacher.public_controls --packet <packet.json> --draft-dir <task-dir> --output <receipt.json>`.
The receipt includes the engine's suggested read with its exact arguments,
the decision to defer, the write ready for effect inspection, or the action
recommendation. For a draft with actions, the same command includes the
passing `action_controls` receipt bound to the task, packet, draft, and
review. Record this composite receipt using
`record --worker <worker> --claim <token> --evidence <receipt.json>`. The
standalone `abce.teacher.public_actions` command can be used to inspect
action results during authoring.

For a deferred task, record its task ID, `status` set to `deferred`, and the
specific reason. Use a simulator state readback and preservation checks for
write verification, and an authorized saved-trace model replay to measure
whether the model followed the suggestion.

To make write verification reproducible, place a `feedback-effects.json`
beside the source controls. Give it the task ID and one synthetic
`initial_state`. Map named `checks` to a native assertion and its expected
boolean `before` state. Each case gives a list of tool arguments to execute
and the complete `expected` after-check map. Include one correct run and one
counterexample over the same world. Name at least one actual effect and
include preservation checks for relevant protected state.

Use an empty `calls` list to represent a stop that omits the expected
effect. Its expected assertions must equal the starting assertions.
Retain a separate successful call sequence in the same suite.

Run `python -m automationbench_v1.calibration.feedback_effects --packet <packet.json> --suite <feedback-effects.json> --output <effect-receipt.json>`.
The runner restores a fresh world for each case and retains invocation and
final-state digests. A tool accepting a call and the after-checks passing are
separate results. The integrated public controls command also runs this file
when present and records its receipt alongside the source results.

Each check's `assertion` is passed directly to the native assertion handler.
Use the field layout in that handler. For example, the calendar
`google_calendar_event_field_equals` takes `event_id` alongside `type`,
whereas `monday_action_exists` expects the action fields inside `params`.

For a value exposed by a native readback, use a receipt check with
`before: false`, a `receipt` containing the named call and its concrete
`path`, and one matcher. Use a non-null JSON `equals` value for exact comparisons or
`starts_with` for a case-sensitive text prefix. Bind the read's record ID
from the earlier successful write using `result_args`. For Gmail,
a full message read can check the exact `to`, `cc`, and `bcc` lists
separately. Missing fields or receipts fail the check, including when
the expected value is an empty list. Keep native assertions for
preserved records and final-state requirements after later calls.

A tool that creates a record on a search miss can have a guarded write
stage. It cannot supply a read prerequisite. Check the native branch or
stored effect before crediting a creation.

An earlier write receipt can apply only when the proposal sets an exact
collection member. Use `when_collection_contains` with `argument` and
`member`. The interpreter compares trim-normalized CSV tokens or string
list elements case-sensitively. Other proposals receive `inapplicable`.
Use `from_text_argument` to require nonblank originating text and
`result_identity_path` to require a native record identifier in addition to
the confirmed target. For an atomic writer, `inline` declares its nonblank
`text_argument` and native result scope. `inline_proposed` has no observed
receipt. Add tests for an earlier acknowledgment, a competing same-turn
write, and incomplete or unrelated receipts. A native effect check still
verifies the correct text, visibility, and preservation.

Use `completion` for a declared single write that must happen before an
ordinary final reply, such as a summary alert after verified tracker rows.
Give the write a `single_write` acknowledgment with its result identity.
Its aggregate `after_actions` requirements also apply at the final reply.
The completion can bind known arguments from a complete source, or reuse
the write's binding. Map those arguments to concrete native receipt paths
with `result_arguments` and use `nonempty_result` for required text.
The engine checks the earlier decision prefix before counting a receipt.
Premature, repeated, or uncertain delivery calls for review before retrying.
For a calculated write, the final-reply check uses the current selected
population. A missing write can include the verified total and eligible
listing in its note. Keep calculated prose out of the binding. The checker
holds if the calculation is unresolved or there are no eligible rows.
It also checks the earlier acknowledged call against the current
calculation. A different eligible part at the same total can require
review before any repeat. A native receipt confirms acknowledgment of
the earlier call. Use simulator or tool readback to verify stored text.
The check only runs on a normal terminal reply. In action controls, include
both a missing write and an acknowledged write, with `terminal_reply` and
expected completion status keyed by tool. Verify message content and other
effects independently.

The public reference bundle includes `feedback_effect_expectations.py`.
Run it with system Python and your `feedback-effects.json` before handing
off a suite. This checks that the expected outcomes include one positive
case and a negative contrast on the same world. The integrator still runs
the actual simulator and native readback.

When a dependent write needs a newly created ID, give the earlier call a
unique case-local `id`. In the later call, use `result_args` to map the tool's
argument to that call and a path into its successful native response. For
example, `"task_id": {"call": "create_task", "path": ["results", 0, "id"]}`
copies the ID from the first returned result. Use JSON integers for list
positions. The path must resolve to a nonempty string or an integer.
For a missing-ID counterexample, set `expect_blocked` on the dependent
write. The receipt records whether the write was skipped and, on a
successful binding, the digest of the source invocation.

A native after-check can independently use the same receipt. Add a
`result_args` list to the check, for example
`[{"target":["params","item_id"],"call":"created","path":["results",0,"id"]}]`.
Provide `"params": {}` or its fixed fields in the assertion, leave
`item_id` unset, and set `before` to false. An unavailable ID leaves the
check false. The receipt shows the assertion target and source invocation
digest so an accepted write against a different record cannot satisfy it.

A deferred task can still retain a passing standalone effect receipt. Include
that receipt as `native_effects` and copy its `packet_sha256` into the defer
record. The queue checks both against the claim. The task remains deferred.
