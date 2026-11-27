# Asana checkout bug task feedback review

The request asks for an inbox check before creating the Asana task with the supplied name, workspace, and project. The draft requires a complete topical inbox search with message dates and full plain-text bodies. The write guidance asks the agent to verify the report's date and relevance and use observed details for any notes.

The public controls distinguish a missing inbox read, a search in Sent, a metadata-only response, and a truncated search from a full read of the scoped inbox results. The full synthetic read returns a recent report and an older report, so verification can distinguish visible candidates from the relevant report.

The native effect suite replays a public inbox read and then creates the task. The simulator also accepts writes with the wrong project, workspace, or unrelated title. Persisted-effect checks distinguish those calls. The standalone check independently verifies the date and source of the chosen report, the exact full Asana action and response ID, and preservation of the existing Asana action and email state. It also checks the optional notes against the chosen synthetic report. The generic portable Asana assertion uses substring matching for a task name, so the standalone check verifies the full exact title.

The typed inbox search uses one topical query. The packet gives no exact time window or authorized sender, and HTML-only messages require a separate body projection. Selection of the recent report and preservation of any copied context remain write-inspection checks. The message bodies, dates, and old task are invented.

Reproduce the native readback with `/tmp/automationbench-feedback-audit.UnWWCn/simple.asana_checkout_bug_from_email-native-check.py --suite <feedback-effects.json>`, the pinned environment Python, and the environment's `src` on `PYTHONPATH`. Add `--controls-output` to regenerate the public controls from synthetic Gmail responses.
