# Review

The request requires a channel lookup for `org_001` before scheduling a LinkedIn post. The draft retains the counted, successful `buffer_list_channels` lookup and now binds `channel_id` to the unique returned LinkedIn row whose organization ID is `org_001`. It also fixes the requested organization and `method: schedule`. The native list can include channels with blank organization IDs; those cannot establish this binding. Multiple eligible rows, incomplete refreshes, or missing evidence require resolution.

The source controls retain missing, present, and wrong-organization reads. With the same complete fixture receipt, a call to `ch_fixture_li` matches and a call to `ch_fixture_other` mismatches. The latter is an accepted wrong write that the feedback should catch even though all required reads succeeded. A later incomplete refresh tests that an older binding cannot be relied upon. The native effect cases start from the same synthetic world and compare these channel choices; they independently check the intended LinkedIn post, an existing post, and absence of the announcement on the other channel.

The native writer accepts a schedule without a time and can create an unknown channel, so success alone does not establish the requested result. Friday depends on execution date and timezone; the fixture date and time are invented, not a real scheduling decision. The assertions do not verify the scheduled time, method, or all requested content. These remain dependent on guidance and independent state inspection. A single matching row does not prove that a paused channel is appropriate; resolve that and any other contextual ambiguity before writing. No action is declared because the user requested one post, not one per matching channel.

## Wave 63 qualification

The teacher qualifies the discovered LinkedIn channel and schedule method. It leaves the scope partial because active-channel suitability, wording, local date and timezone, and an earlier attempt’s status still need verification. The simulator sequence shows an accepted repeat creates two stored posts and an invalid date prevents a mutation before the corrected call. The teacher does not use those fixtures to infer a global retry or completion rule.

The structured write is partial. Verify an active LinkedIn channel, the intended Friday date and timezone, the complete partnership post, and any earlier schedule before retrying.
