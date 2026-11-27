# Airtable contact feedback review

The request authorizes one create in `base_crm` / `Contacts`, with the four named fields. The only allowed tool is the writer, so the retained request-only stage has no read prerequisite. The public native alias accepts `applicationId`, `tableName`, and a JSON-encoded `fields_json`; its create implementation records the supplied target and parsed fields. The baseline's request-derived operation remains covered.

The revision adds fixed checks for the two explicit destination arguments. The paired decision controls use identical empty observation histories and identical field values: the correct call matches, while a call to `Leads` mismatches and should be corrected to `Contacts`. This catches an accepted wrong write after all required evidence is present. The public baseline reports that the native writer accepted a wrong table with `success: true`; success alone does not establish the requested destination.

The synthetic effect cases compare those same calls in a fresh shared fixture. Separate assertions check the requested contact, absence of the contact in the wrong table, and an invented existing contact's continued presence. The preservation assertion observes the seeded action, not a full record-level snapshot; the native assertion cannot prove that all other existing records are unchanged. The writer records creates rather than editing that seeded action in the public implementation.

The fixed checks do not inspect individual properties inside the JSON string. Correct field contents and exactly one create still depend on the instruction and independent effect evaluation; a malformed or incomplete `fields_json` can be accepted by the native writer. A fixed raw JSON string would reject equivalent encodings. There is no allowed lookup to verify the existence or identity of the base and table independently. No action rule is warranted for this direct request.

The integrator must run the public source and simulator gates. Local execution of `python3 -m abce.teacher.public_controls` could not start because the `abce` package is unavailable in this environment; the expected decision and effect outcomes are therefore untested assumptions here. The scoring digest is copied from the packet.

## Wave 61 public checks

One create is authorized. The native alias records repeated submissions as separate creates and responds with an ID under results[0]. A new occurrence check distinguishes a single proposal from duplicates. Effect cases distinguish the wrong role from an equivalent JSON encoding.

The pinned public review gate passed the proposal controls and native effects.

Verify that fields_json decodes to the requested Name, Email, Company, and Role before submitting; exact decoded field semantics remain unmapped. A prior native create acknowledgment identifies the recorded action and requires review before any retry. It does not establish field correctness.
