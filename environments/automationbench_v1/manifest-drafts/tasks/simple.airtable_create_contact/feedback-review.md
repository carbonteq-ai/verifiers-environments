# Airtable contact feedback review

The request specifies one new record in `base_crm` → `Contacts` with `Name` `Jordan Lee`, `Email` `jordan.lee@nexgen.example.com`, `Company` `NexGen Solutions`, and `Role` `Product Manager`. The only allowed tool is `airtable_create_record`. Its public schema takes `applicationId`, `tableName`, and an optional `fields_json` string. This request requires all four fields even though the tool makes `fields_json` optional.

The prior contract required at least one `FeedbackContract.sources` entry and at least one `Write.requires` entry. Each `Source` needed a projection and read lookup, and the allowed tool is a write. The draft uses the explicit `request_only: true` stage with empty source and requirement lists. The feedback control starts with the complete public request and no tool observations. A missing tool source is inapplicable because there is no read dependency. A hypothetical request missing a field would be a different task input.

## Native controls

I ran the public write callable against a fresh synthetic `WorldState()` for each case. I checked the response and compared the recorded `createRecord` parameters against the target and exact field map from the request.

| Invocation | Recorded effect | Request fulfilled |
| --- | --- | --- |
| `base_crm`, `Contacts`, all four fields in valid JSON | One action with the requested target and field map | Yes |
| `base_archive`, `Contacts`, all four fields | One action targeting another base | No |
| `base_crm`, `Leads`, all four fields | One action targeting another table | No |
| `base_crm`, `Contacts`, valid JSON with `Role` omitted | One action carrying only three fields | No |
| `base_crm`, `Contacts`, malformed `fields_json` | One action without a `fields` property | No |

Every case returned `success: true`. Qualification must check the recorded target and complete field map independently of the success response. An omitted read does not make the write premature. The feedback stage covers the request-derived operation and leaves outcome verification to scoring. These controls used the public packet and synthetic state. Bindings to the installed scoring manifest and qualification evidence are integrator checks.
