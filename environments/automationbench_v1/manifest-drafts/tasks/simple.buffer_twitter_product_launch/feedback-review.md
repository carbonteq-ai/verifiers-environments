# Review: simple.buffer_twitter_product_launch

The request requires a channel lookup for `org_001` before scheduling one launch announcement. The draft retains the complete, successful scoped lookup and Twitter and organization row predicates. It now binds `channel_id` and `organization_id` to the unique eligible row. With the same complete receipt, the correct Twitter proposal matches; the accepted proposal using the LinkedIn channel must be caught as a mismatch. Missing and wrong-organization reads leave the binding unavailable, and an incomplete later refresh supersedes an earlier usable binding. The source can remain observed while the binding is unavailable.

The native cases retain the same starting world for each call. The correct and wrong calls independently check the intended Twitter post, the existing post's preservation, and absence of the launch post on the other channel. The native writer can create a missing channel, so acceptance alone does not establish the correct destination. Fixture identities and existing content are invented; request details are public. No per-record action is declared because the user requests one announcement, not one per channel.

The binding requires a unique eligible row; multiple Twitter rows, a blank organization ID, or an incomplete lookup require further resolution. The public list implementation can include blank organization IDs, so the explicit organization predicate is conservative. Paused-channel eligibility remains a judgment for the writer. The request does not specify the scheduling timezone, exact morning time, or event year. The fixture's 9 AM EST on November 28, 2026 is illustrative. Native assertions do not verify the scheduled timestamp, method, full copy, or event year; those remain dependent on interpretation and independent inspection.


## Wave 63 refinement

The Buffer receipt supplies post_id for retry protection. Same-prefix duplicate, acknowledged and uncertain cases exercise that guard, and native replay counts the resulting posts independently. The relative schedule and full wording still require interpretation. The timestamp check uses an illustrative clock.

A qualified destination and scheduling mode yield a partial decision while the relative time and requested copy remain unresolved.

Integration review retained the native repeat witnesses. Public checks do not qualify a prior attempt solely by tool name. The exact intended repeat remains unresolved.
