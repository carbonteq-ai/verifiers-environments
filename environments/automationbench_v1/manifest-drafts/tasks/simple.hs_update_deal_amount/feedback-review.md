# Wave 61 public evidence review

The native deal update mutates stage when given dealstage. The approved argument set is deal_id and amount. The contrast keeps the target and new amount correct while changing the protected stage, so correct amount and count alone would miss the error.

The request identifies deal_002 and specifies $38,000. The only allowed tool is the writer, so this is request-only; there is no supported read prerequisite. The fixed-argument check compares both the requested target and amount. The positive decision control proposes those values; negative controls use the same empty evidence history and propose an accepted wrong amount or another target. These should be caught before the write.

Public native evidence: `native_tools/zapier/hubspot/crm.py` defines `hubspot_update_deal(deal_id, ..., amount, ...)`, updates any supplied fields on an existing matching ID, and returns `success` and `deal_id`; it returns failure for a missing ID. Thus the synthetic wrong-target and wrong-amount writes are accepted when the records exist. `native_assertions/hubspot.py` supports deal identity, name, stage, amount and count checks. Effects independently check the desired amount, target name and stage, another deal, and count. The fixture values other than the request's target and name are invented.

The new allowlist holds unrelated optional fields. The native effects independently check the stage, name, unrelated deal, and count. The request provides the ID and name, but the allowed tools provide no read to independently verify their association; the synthetic fixture assumes it. No action is declared. No live services were used.

The pinned public runner passed all 4 synthetic native effect cases. The mapped public controls also passed.
