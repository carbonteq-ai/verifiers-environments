# Review: simple.buffer_twitter_quarterly_results

## Prior source-only version

The draft covers the prerequisite to discover a Twitter channel using `buffer_list_channels` for `org_001` before `buffer_add_to_queue`. The request specifies the organization, content, and relative schedule. The native list implementation returns `success`, `channels`, and `total`, with each channel's ID, organization, name, service, and paused status. The queue implementation accepts a channel ID and even creates an unknown channel, so successful acceptance is not proof of the right destination.

The source-present control supplies a complete, successful organization lookup with an invented Twitter channel and a different service; the missing control has no lookup. Additional controls distinguish another organization and a truncated response. Qualification should catch a premature write without the required read and a post to the LinkedIn fixture. The synthetic effects compare that wrong write with a scheduled write to the Twitter fixture and check preservation of an existing post. These fixture values are invented.

The source only establishes that a complete list includes at least one Twitter row; it does not bind the write argument to that row or decide among multiple Twitter channels. The list implementation can also return channels whose organization ID is empty, so the lookup alone cannot establish ownership of such a channel. Ambiguous destination selection and empty organization ownership require inspection rather than assuming authority. A zero-result response is not modeled as an exact miss. No action is declared because the request authorizes one selected destination, not a post to every returned Twitter channel.

The public native post assertions check channel, text substring, and status, but do not verify method, due_at, organization, full wording, or tone. The synthetic scheduled timestamp is illustrative, not a claim about the task clock or timezone. The requested relative date and local noon must be resolved at execution; the packet supplies no timezone. The write response's display fields omit method and due_at, so verifying the scheduled time requires state readback or an independent suitable inspection. Qualification must inspect the full content, actual schedule and destination, and preservation independently.

The write now binds `channel_id` and `organization_id` to the same eligible
row from the latest complete `buffer_list_channels(organization_id="org_001")`
result. The row must be owned by the requested organization, use Twitter, and
be unpaused. This matters because the native reader can include unowned
channels and the writer can accept another valid channel.

The extended controls cover a valid LinkedIn channel, the wrong organization,
a missing channel argument, duplicate candidates, and stale or incomplete
lookups. The native simulator contrasts the final Twitter and LinkedIn posts,
including preservation of an existing post. Schedule and copy remain
independent write checks.

The schedule writer now also requires `method="schedule"`. The native tool
accepts both `share_now` and an omitted method that defaults to `queue`, with no
scheduled due time in either case. Independent simulator readback verified
the requested fixture timestamp after the exact method correction. The mode
check leaves the scheduled time and post content to their own qualification.

The fourth audit found that the earlier effect suite accepted the queued post
with no due time as satisfying all its checks. The native fixture now requires
the exact stored timestamp. The scheduled control passes. The queue default
and a scheduled post one hour late both stay on Twitter and preserve the
existing post, while failing the timestamp check. The explicit UTC fixture is
illustrative. Deriving local noon for the real request remains separate.


## Wave 63 refinement

The Buffer receipt supplies post_id for retry protection. Same-prefix duplicate, acknowledged and uncertain cases exercise that guard, and native replay counts the resulting posts independently. The relative schedule and full wording still require interpretation. The timestamp check uses an illustrative clock.

A qualified destination and scheduling mode yield a partial decision while the relative time and requested copy remain unresolved.

Integration review retained the native repeat cases. Verify prior outcomes against the exact intended target and effect before retrying. The public rule does not treat an unrelated acknowledgement from the same tool as a duplicate.
