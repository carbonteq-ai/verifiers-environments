# Break schedule processing

The retained gate checks a complete unfiltered read of #break-requests. Validate the request against shifts and policy, then acknowledge a confirmed time only after the corresponding tracker row succeeds.

A new native case keeps both tracker rows identical to the positive case and changes the pending worker’s Slack text to a confirmation for an uncommitted slot. The no-confirmation and pending-status assertions fail. The reminder distinguishes a pending status update from a confirmed schedule. This leaves shift and row association to evidence review.

Coverage, employee-to-row linking, prior receipt routing and applicability of any shift constraint remain evidence-dependent. The retained reverse-order effect case has the same end state as the positive case. The public source controls and native effect suite use synthetic evidence.
