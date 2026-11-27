# Review of social content calendar

The request supplies the queue spreadsheet and worksheet IDs and asks for scheduled posts in a content calendar. The write rule retains the complete queue read and adds a populated row requirement for `google_sheets_add_row`. The supported payload follows native argument precedence and checks for at least one nonblank supplied value. The calendar destination, headers, individual post values and dates still depend on discovery.

The synthetic controls retain unread, complete and truncated queue cases. With an identical complete queue and destination, a populated row reaches write inspection and a whitespace-only payload defers. A response for a different resolved worksheet also fails the queue prerequisite. The queue lookup covers A:Z from row one, up to 1,000 rows. An empty, wider, or larger queue needs additional evidence.

The simulator retains the scheduled-row and wrong-date cases and adds a capitalization-only rewrite and an append to the wrong worksheet. Calendar readback compares the full synthetic cells object exactly, so the rewrite fails even when the row-existence predicate passes. Row counts detect the extra queue append and verify one calendar row in the positive fixture. The simulated title, calendar ID, columns, platform and date are illustrative values.

The named source files consulted were `automationbench/tools/zapier/google_sheets/row.py` and `automationbench/rubric/assertions/google_sheets.py` in AutomationBench at `dc8db69bbc021276d98f4aa2a57826e5716556f2`, and the corresponding vendored files under `environments/automationbench_v1/src/automationbench/` in Verifiers Environments at `a6d779fc1fdfde23f86e297125b3381b140cec2f`.

The packet leaves the calendar identity, the social media manager's identity, the latest policy and last month's approach open to discovery. The qualitative instruction asks for this evidence before appending. The typed payload rule checks shape. Exact preservation, placement, and policy compliance for a real schedule still require evidence about the discovered calendar and rows. Notification recipients and conditions remain unspecified.

The added same-queue controls exercise the native values alias on its own and the higher priority cells argument masking it. Simulator readback detects the masked payload. The typed result identifies partial scope because actual calendar identity, guidance, and date-to-content mapping require discovery.
