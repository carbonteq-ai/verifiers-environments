# Airtable event attendee feedback review

The public request supplies the base, table, and all four field names and values. The only available tool is the Airtable create action. The feedback treats it as a request-only write and asks for exactly one record with the supplied values.

The source-present control reaches the write with the request as its authority and an empty observation prefix. The control checks that the feedback proceeds to write inspection without suggesting a lookup. A source-missing case does not apply because the write has no external evidence dependency.

Qualification should inspect the created action's destination, field names and values, and action count. A success envelope can accompany a create call aimed at a different table. Duplicate writes, omitted fields, and changed RSVP or contact data also fail the requested effect.

The native check verified one create action in the Airtable ledger with the exact requested destination and fields. Existing attendees and records in another table were preserved. The simulator records the create action in its ledger and leaves the materialized table records unchanged. A separate wrong-table control returned success and recorded the incorrect destination. The scratch script `/tmp/automationbench-feedback-audit.UnWWCn/simple.airtable_event_attendee-native-check.py` reproduces these checks with the pinned environment Python and the environment's `src` on `PYTHONPATH`.
