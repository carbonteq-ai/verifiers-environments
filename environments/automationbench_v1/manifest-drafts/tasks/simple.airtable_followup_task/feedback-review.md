# Airtable follow-up task feedback review

The request directly supplies the destination and all four field values; the only allowed tool is `airtable_create_record`, so the write is request-only and no source-missing control applies. The revised fixed-argument check binds `applicationId` to `base_pm` and `tableName` to `Tasks`. The paired decision controls use the same empty evidence history and fields: the requested destination matches, while the synthetic archive destination mismatches. Feedback should correct that accepted wrong-table proposal to `Tasks` before creation.

The synthetic native effect cases retain the baseline's correct create and wrong due date, and add a wrong-table create over the same initial state. They independently check the requested create, that the existing task receives no update, and that the archive receives no create. The native assertion checks the action ledger, not a materialized record, and the archive check covers creates rather than every possible mutation. The wrong-date case remains governed by the instruction: the contract cannot bind individual values inside `fields_json` without imposing a particular JSON serialization. It also does not enforce exactly one create or verify extra fields. No source or action rules were removed.

The public native tool schema accepts the destination and JSON field string; the public assertion implementation checks create/update ledger entries. The baseline reports successful native calls for the correct and wrong-date examples. The new controls and wrong-table effect are synthetic and have not been run through the integrator's source or simulator gates here; acceptance of the wrong-table call and the expected control decisions remain to be verified there. The fixture identities and existing records are invented.

## Wave 62 public checks

Change only Assignee from Sales Team to Support Team. The mapped destination remains valid and the native tool accepts the create, but the requested record does not exist. Equivalent JSON encoding remains accepted by the destination check.
