# Review: simple.hs_update_contact_phone

The public request supplies the exact contact ID and desired phone. The draft requires those two arguments on the permitted update tool, with no read prerequisite. The native implementation looks up by `contact_id`, changes each nonempty supplied field, and returns `success` and the updated contact; a nonexistent ID returns `success: false`. It also accepts other fields and property maps, so the instruction calls for preserving the rest of the record. Fixed-argument checks alone do not prevent extra fields or property maps from changing other data; effect inspection is needed for that obligation.

The positive control proposes the requested ID and number without observations. Contrasts propose a different ID or number. Synthetic effect cases exercise the actual phone change and a wrong-target write, checking selected existing fields, the other contact's phone, and contact count. The fixture is invented except for the publicly requested identity and number. The tool's result does not independently establish that the ID belongs to the named person before the write, and no read tool is allowed; verification of that identity and full-field preservation remains outside this draft's available evidence. An unsuccessful update must not be reported as successful.

The integrator must run the source and simulator gates. Local execution of those gates is untested unless a receipt is explicitly recorded here; the synthetic cases are not evidence of the real task's initial state or committed outcome.

## Wave 64 controls

A same-contact wrong phone receipt still identifies Emma, but fails the requested value. A separate correct-phone write mutates the company, so the original preservation assertion detects collateral damage. Property maps can supply or override phone. The baseline direct-argument rule cannot normalize those encodings or calculate a full field diff. A failed update on an absent fixture record must not be reported as complete. No HubSpot read tool is supplied for independent verification.

The explicit partial scope is exercised with both a map override and a collateral direct update. The native-only alias control shows the JSON-only update succeeds. The existing public literal phone check remains unable to treat an alias-only call as matched while still rejecting the wrong direct value; it is retained to preserve the baseline check.
