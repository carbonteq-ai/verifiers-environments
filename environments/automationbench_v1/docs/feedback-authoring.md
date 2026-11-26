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
The models in `src/automationbench_v1/feedback_contracts.py` define the schema.
Use the task's exact digest from the packet. The integrator validates the
digest again and publishes qualified companions under
`src/automationbench_v1/feedback_tasks/<task>.json`.

Each source has an ID, a human label, fields with expected shapes, one or more
projections of actual tool responses, and a supported lookup. Project lists
with `"*"` in the path. A projection can also select an object directly.
Use response matches for source identity, such as a named spreadsheet ID,
and row matches for task predicates, such as ticket status. Argument matches
bind the response to an actual earlier invocation. For collections that
return a total, a population count can require that the selected result
contains that many rows before task filters apply. Field types are `text`,
`nonempty_text`, `nullable_text`, `text_list`, and `present`. An empty tags list
and an empty text field are valid observations where the data allows them.
Missing properties leave the source unresolved.

Linked sources refer to an earlier source field and match the referenced
record against their own `result_key`. The lookup's `record_argument` must be the
actual tool argument that binds the request to that record. For Zendesk the
ticket's `organization_id` points to an organization result's `id`. A
conditional link can test an earlier observed policy field, such as the
worksheet's condition type. Use the conditional link only when its policy is
actually visible.

The write stage names exact allowed write tools, source IDs needed for those
writes, and a short public instruction about how to apply the evidence.
Explain each material branch and any records the user asked to preserve.
Keep expected field values, answer IDs, and rubric details in scoring and
review. Use only source descriptions and task-directed operations in the
instruction. A literal tool argument must be public, such as an explicit
spreadsheet ID or a topical search inferred from the request. Prefer this
over copying an ID out of a simulator fixture.

In `feedback-review.md`, describe the requirement that would be missed,
a source-present control, a source-missing control, and a wrong or premature
write that qualification must catch. State which obligations the draft
covers and any deferred gap. Sources and tool limitations that recur across
tasks belong in one integrator-owned adapter issue.

The authoring queue defaults to ten tasks per batch. Assign each worker
exclusive ownership of one task directory. The integrator owns shared source
schemas, runtime adapters, and admission. Compile and inspect each proposal,
check positive and negative controls, and replay available development traces
through the actual simulator. Check the read before the relevant write and
the committed outcome independently. On a reserved task, public-only drafts
can pass schema and synthetic controls. Blind evaluation evidence stays in its
existing qualification boundary.
