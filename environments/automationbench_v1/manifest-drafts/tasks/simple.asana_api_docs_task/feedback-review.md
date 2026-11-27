# Asana API documentation task feedback review

The public request gives the exact task name, workspace ID, Engineering project ID, and due date. The only allowed tool creates an Asana task. The request-only control reaches write inspection from an empty observation prefix.

The native create tool stores `workspace`, `project`, `name`, and `dueDate` in the Asana action ledger. The agent can use `due_on` as a date alias. The portable effect suite checks the requested values and a preserved preexisting task. It includes three otherwise identical writes that change the workspace, project, or due date. All three calls can return success, so the persisted effect decides whether they match the request.

The independent native check verifies one new create action per case, its exact full parameter map and response ID, and preservation of the complete prior Asana action. The generic portable assertion allows substrings when matching a task name, so the independent check compares the entire name and payload. The simulator supplies action-ledger readback for this tool.

Reproduce the independent readback with `/tmp/automationbench-feedback-audit.UnWWCn/simple.asana_api_docs_task-native-check.py --suite <feedback-effects.json>`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`.
