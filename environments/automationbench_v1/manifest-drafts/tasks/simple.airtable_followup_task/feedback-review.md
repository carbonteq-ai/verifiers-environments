# Airtable follow-up task feedback review

The request supplies the base, table, and all four field names and values. The only visible tool creates Airtable records. The draft treats this as a request-only write and directs the agent to create one record with the exact requested fields.

The positive control proceeds to write inspection with an empty observation prefix. The request supplies the information required for the write, so the source-missing case is inapplicable.

The intended effect is one create action in the requested base and table with the exact name, date, priority, and assignee. Qualification needs to catch a wrong destination, an omitted or altered field, or more than one matching action. An Airtable success response does not establish those conditions.

The native synthetic check verified the exact create entry in the Airtable action ledger and preservation of existing records. A separate create call with a changed due date returned success and committed the changed value. The native create tool records the action in the ledger while the materialized table remains unchanged. Reproduce both checks using `/tmp/automationbench-feedback-audit.UnWWCn/simple.airtable_followup_task-native-check.py`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`.

The portable `feedback-effects.json` suite replays the two accepted writes from the same synthetic state. It checks for the requested record and confirms the existing task received no update action. The standalone check also compares the full materialized base and the exact create payload.
