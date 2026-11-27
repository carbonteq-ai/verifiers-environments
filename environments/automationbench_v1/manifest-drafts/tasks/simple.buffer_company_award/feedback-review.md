# Public feedback review

The typed check requires Buffer schedule mode. Omitting the mode defaults to queue despite the timestamp. In native replay, immediate share succeeds on the same channel but creates a sent post and fails the queue assertion.

The effect assertion sees queue status, not the stored due time. The Friday afternoon timezone, scheduled_at presence and accuracy, and channel suitability still require inspection.
