# Airtable contact lookup and VIP creation feedback review

The user explicitly asks for an email lookup before creating a new VIP record.
The prerequisite binds `airtable_findRecord` to `base_crm`, `Contacts`, the
`Email` field, and the exact requested address. A positive result must contain
a record ID and the literal email. A direct table hit has the native
`_zap_data_was_found` marker. A fallback search result without that marker must
identify the requested base and table in its payload because the fallback can
return results from another scope. The write uses the publicly supplied Name,
Email, and Status for one new record and preserves the existing contact.

## Synthetic controls

- **Confirmed source.** An exact email lookup in the named base and table
  returned the original record. A fallback result that explicitly identified
  the same base, table, and email also satisfied the prerequisite.
- **Confirmed miss.** The exact canonical call with `isExactMatch: true`
  returned `success: true`, `found: false`, and an empty `results` list with
  the native integer `count` equal to zero in the same response object. The
  decision defers creation. A later exact miss supersedes an earlier hit, and
  a later qualified hit restores write inspection.
- **Missing or wrong source.** No lookup, a hit in another base or table, a
  search by Name, a substring email hit, and wrong-base fallback metadata
  leave the prerequisite unresolved. Empty replies also leave it unresolved
  when the arguments change scope, add a view filter, use fuzzy or implicit
  match mode, or when the response has a missing or malformed collection or
  a missing, nonzero, or boolean count. A truncated response to the exact
  lookup makes the source unavailable and defers the write. Search hits and
  misses produced no state change.
- **Committed effect.** The native create tool recorded exactly one new
  Airtable create action in `base_crm` and `Contacts` with `Name` equal to
  `Jordan Lee`, `Email` equal to `jordan@example.com`, and `Status` equal to
  `VIP`. The stored action had a new ID. The persisted base tables, original
  record fields, and unrelated records were unchanged. The follow-up find call
  still returned the original record. Direct persistence readback is needed
  for the create action because this tool stores it in the action list, while
  Find Record searches the original table records and search fallback results.
- **Premature wrong write.** The create tool accepted a write to a different
  table in a world where the requested exact lookup returned no contact.
  A successful create response therefore cannot establish lookup order or
  destination correctness.

The native tool returns the same empty body when a table cannot be resolved.
The negative evidence therefore confirms that the lookup returned no match
for the requested arguments. Table existence needs separate evidence. A
fallback with incomplete source identity or without the returned `Email`
field remains unresolved. Persisted write arguments and protection of the
existing contact are verified separately in the synthetic outcome control.
This review used only invented simulator state and the public packet.
