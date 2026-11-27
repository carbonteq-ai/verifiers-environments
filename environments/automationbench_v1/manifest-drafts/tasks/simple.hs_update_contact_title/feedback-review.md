# Wave 61 public evidence review

The native contact update accepts both direct email and properties mutations. The approved argument set is contact_id and jobtitle. Same-prefix effects prove that either extra argument can change Diana’s address even as the intended title changes and the other contact remains intact.

The request identifies contact `hs_003` and the exact desired job title. The only permitted tool, `hubspot_update_contact`, accepts `contact_id` and `jobtitle` directly; its public implementation finds the contact by ID, updates provided fields, and returns `success` and `contact_id`. No read tool is available or required to derive these arguments. The request-only stage fixes both arguments. A correct proposal is contrasted with proposals for another contact and for an incorrect title, using identical empty histories. In particular, the wrong-target call can be accepted by the native tool when that contact exists; feedback should catch it before execution.

The synthetic effect suite independently checks the requested title, preservation of the target's email, and preservation of another contact's title. Its wrong-target case expects both a missed target change and a changed protected contact. These identities and initial values are invented except for the request's target and title. The new allowlist holds extra arguments, including the two native paths exercised by these controls. The allowed tool does not independently establish that the named person matches the ID before the update. An absent ID returns failure; the writer must inspect the acknowledgment rather than claim success solely from its proposal.

The pinned public runner passed all 4 synthetic native effect cases. The mapped public controls also passed.
