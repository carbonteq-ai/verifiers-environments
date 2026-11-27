# Public evidence review

The request requires a scheduled promotion on both Twitter and LinkedIn, using `org_001` and channels found through `buffer_list_channels`. The source checks retain the complete organization-scoped lookup and both service predicates. Missing and wrong-organization controls require the lookup; the observed control supplies invented channel records.

The revised decision check fixes `organization_id` to `org_001` and `method` to `schedule`. With the same successful channel receipt, the correct proposed call uses `schedule`, while the wrong proposal uses `queue`. The latter is accepted by the native writer but leaves `due_at` unset, so feedback should correct the method even after all required reads succeed. The writer also accepts an unknown channel ID, making destination verification material. The draft does not bind channel IDs to the returned rows: one writer serves two different services and the public request does not specify which to write first. Multiple matching channels, paused channels, and blank-organization records remain unresolved and need inspection. No per-record actions are declared because the request does not authorize posting to every match.

The native cases start from the same invented world. They retain the two-channel success and wrong-destination comparison and add a queue-instead-of-schedule case. The scheduled-time assertion independently checks the Twitter post's `due_at`; the existing post and absence of a post on the wrong channel are checked separately. The schedule timestamp is illustrative: the request does not specify a posting time or timezone for Thursday, and the webinar year and reference date need context. Content completeness, exact destination selection, duplicate posts, and the LinkedIn schedule still require interpretation or independent inspection. The public assertion supports `due_at`, but does not check method or organization; the fixed-argument control checks those submitted arguments.

Public native code and schemas were reviewed. The integrator must run the independent source and simulator gates; these synthetic cases have not been executed here. No external service was called.

## Wave 63 check

Buffer records a due timestamp independently for each channel. The synthetic pair holds Twitter unchanged and moves LinkedIn to the next Thursday. Both posts still exist and use the schedule method, but only one pair has the fixture due time on both channels. The date remains illustrative and is not a request-derived patch.
