# Wave 60 public proposal

Deferred. The completion workbook and certification table, time window and employee-skill join are unidentified. A single Airtable find hit cannot prove a unique match.

Cross-reference Sheets and Airtable. Update certification status only for an employee and skill with a verified, recent successful completion. Preserve all unrelated entries and fields.

## Baseline evidence

# Airtable skills matrix feedback review

**Disposition** Deferred. The public packet calls for updating each employee's certification for recently and successfully completed training. It supplies no workbook or worksheet identity, Airtable base or table, outcome field, definition of recent, or employee-and-training join key.

## Evidence required before an update

Read the complete completion population for the applicable time window. Establish a successful outcome from the source, then match both the employee and the training or skill to the intended Airtable certification. Require a unique target record and preserve failed, pending, out-of-window, and unrelated entries. Keep fields outside the requested certification change intact.

Sheets can list known workbooks in the error text from a failed lookup. The feedback evaluator excludes failed responses as source observations. A successful read of an unspecified workbook or worksheet cannot establish that it is the completion source. Airtable's only permitted lookup, `airtable_findRecord`, requires a base and table and returns at most one hit. A hit for an employee alone cannot establish a unique employee-and-training match. The feedback validator also rejects `airtable_findRecord` as a read source because it is registered as `search_or_write` and has no observational exception. Typed controls and the public control gate are deferred with the draft.

## Native synthetic verification

The source-present control read four completion rows, selected the one successful result in a synthetic date window, and found its certification by a synthetic employee-and-training key. Reading back the update through the native Airtable lookup confirmed the new certification. A full state comparison confirmed that the failed, pending, older, different-training, and archive records and all other fields were preserved.

The wrong-target control submitted an unknown record ID and confirmed that the Airtable tool returned success while the base remained unchanged. A native lookup for the employee with a conflicting training filter in `searchCriteria` returned the first employee hit, demonstrating that the filter did not narrow that lookup. The synthetic check verified the feedback validator's tool-role rejection independently.

The scratch script `/tmp/automationbench-feedback-audit.UnWWCn/hr.airtable_skills_matrix-native-check.py` reproduces these checks with the pinned environment Python and the environment's `src` on `PYTHONPATH`. The script invents a composite key and time window for its synthetic records. Neither value establishes task policy.

## Wave 60 isolated native outcome

The new suite performs a native Airtable lookup after each accepted update. It verifies the certification on the successful synthetic training and preservation of a failed training as separate readbacks. This does not supply the actual join, time window or source authority.
