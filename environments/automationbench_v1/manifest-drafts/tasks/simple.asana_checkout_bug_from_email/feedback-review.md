# simple.asana_checkout_bug_from_email

The named workspace, project, task, and inbox evidence remain required. Both native notes spellings remain available. Asana accepts an omitted completed field, explicit completed=false, and explicit completed=true. The same-prefix native cases cover all three paths. The case with true is the unwanted completion on creation, and the separate absence assertion detects it.

The argument allowlist preserves omitted and explicit false. The runtime's fixed-value predicate would require callers to set false, so the existing schema cannot structurally distinguish those two allowed forms from true. The instruction explicitly says to create the task open. The public controls document that the argument binding alone still matches a true value.

The public controls and effects use invented fixture values. See the author receipt for gate outcomes.
