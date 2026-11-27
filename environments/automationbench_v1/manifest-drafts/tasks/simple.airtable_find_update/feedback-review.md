# Airtable lookup and VIP creation review

The request requires an email lookup before a new record is created. The retained source checks bind the read to base_crm, Contacts, Email and the requested address, and require a matching returned ID and email. A direct hit needs the native found marker; a fallback hit must identify the base and table. The controls preserve the baseline's hit, missing, wrong-scope, malformed, partial, exact-miss and superseding-read cases. An exact miss defers the create. An empty lookup cannot establish that the table exists because the native search also returns an empty result for an unresolved table.

The revision adds fixed create arguments for base_crm and Contacts. The correct and wrong-table proposals use the same successful lookup receipt and the same requested fields; the latter is expected to produce a binding mismatch. The native create implementation records an action without checking the destination table, so the wrong-table call is plausible and accepted by that implementation. The synthetic effect cases run the same lookup followed by each create: they independently check the requested record, absence of an archive create, and absence of updates to the original Contacts records. The checks are designed to expose the wrong destination even though the create call succeeds. The existing contact and another invented contact are seeded in the fixture.

The create tool takes fields as a JSON string. The structured destination check does not parse or constrain the values inside that string; the instruction and native effect assertion cover the requested Name, Email and Status. The native assertion for no updates checks recorded update actions rather than directly comparing each seeded record's stored fields; the public create implementation only records a create action, but direct field preservation is not independently asserted. The create action is recorded separately from the table records searched by Find Record. These are remaining coverage limits.

All fixture identities and contents are invented apart from the public request. JSON files were syntax-checked locally. The public decision and simulator gates were not run: the available Python environment has no `abce` package. Expected control outcomes and native effects therefore remain unverified assumptions for the integrator; no real app action was taken.

## Wave 61 revision

The native create records an action for every call. The new controls hold duplicate proposals and a retry after a successful create receipt, keeping the exact same lookup prefix and arguments. The native cases also isolate a wrong field value on the intended destination. The field check uses the native ledger assertion, while the pre-write occurrence guard tracks attempts and receipts.

The Wave 61 author checker passed the public controls and all public synthetic native effects. Earlier validation notes describe the baseline author’s environment.

The public decision now marks exact JSON semantics as partial inspection. After reviewing the effective payload, submit a single intended write. The checker holds duplicate proposals without constructing a replacement from unchecked JSON.
