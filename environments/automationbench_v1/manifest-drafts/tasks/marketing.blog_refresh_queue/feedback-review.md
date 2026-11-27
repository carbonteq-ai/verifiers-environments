# Blog refresh queue feedback review

The request identifies the inventory as `ss_blog_inv / ws_posts` and the notification destination as `#content-ops`. A status write also needs the governing refresh criteria. A topical Slack or Gmail result can supply candidate criteria. The packet leaves the source and version that govern the queue unspecified.

The synthetic records contain a Slack message and an email from the same time that each describe themselves as the current refresh criteria. They set different thresholds and lead to different eligible posts. The authorized search tools return both. Exact inventory and channel identities leave this policy conflict unresolved.

## Native synthetic controls

With the Slack policy explicitly designated as authoritative for the synthetic run, one post qualified. The native effect suite bound the write to the inventory response's workbook ID, worksheet ID, and row ID, then bound the notification to the channel ID from Slack. It checked that the status changed, the below-threshold and already-refreshing posts were preserved, and the intended channel received the summary. The negative case followed the alternate threshold and rounded the reported percentage. The native tools accepted those writes, and the effect checks detected the changed protected status and incorrect notification.

Separate literal readback checked the exact title and percentage in the committed message, the changed status cell, and preservation of the other cells, existing message, and email. The Slack assertion in the effect suite normalizes numeric formatting, so literal readback supplies the stricter verification required by the request.

## Deferred qualification

The wave records a defer for source authority. A write profile needs an authoritative source or a visible rule for choosing the current criteria from candidates. With that evidence, qualify scoped status changes before the summary and preserve the observed names and values verbatim in any notification. The effect suite uses invented criteria and does not establish the benchmark policy.
