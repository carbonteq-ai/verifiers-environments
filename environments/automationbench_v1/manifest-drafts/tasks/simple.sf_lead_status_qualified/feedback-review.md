The request directly identifies lead 00Q003 and requires status Qualified. The only permitted tool is salesforce_lead_update, so no read prerequisite is available or needed to supply those arguments. The draft fixes both arguments. Its request-only positive control proposes the specified update; the same empty history with a different ID or status must be rejected as a binding mismatch. The accepted wrong-target write is material: it can qualify another lead while leaving the requested one unchanged.

Public native evidence: the writer takes `id` and `status`, updates only supplied non-null fields, and returns `success` and a lead on success or an error when the ID is absent. Its optional fields can also modify unrelated attributes. The synthetic effect cases independently check the requested status, the target's company, and another lead's status. They include the wrong target and an extra company change. Preservation of unspecified fields rests on the instruction and effect inspection, not a structured fixed-argument check. No read tool is authorized to independently verify the lead's name or existence before the write; the writer's response must be checked for success. Fixture records and company names are invented except for the public target ID and name.



Wave 61

The argument allowlist now rejects extra field updates. The company-change contrast isolates an extra field while the requested effect still succeeds. A native wrong-value write separately tests the requested value.

The pinned public reviewer validated the proposal and ran its native synthetic effects.
