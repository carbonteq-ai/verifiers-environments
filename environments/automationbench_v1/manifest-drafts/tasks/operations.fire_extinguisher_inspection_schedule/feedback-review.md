# Review: fire extinguisher inspection schedule

The draft requires complete reads of `ss_fire` / `ws_units` and `ws_config` before the event or email. The native row response exposes worksheet identities, `rows`, `total_count`, and `has_more`; the controls contrast missing, complete, and partial reads. The row contents and officer address are invented. The instruction uses the request's deployed-only scope, location-specific intervals, 2026-02-09 reference date, and strict greater-than threshold.

The revision splits the event and email stages and fixes the event's native start and end arguments to 2026-02-12 09:00 and 09:30 UTC. With identical complete worksheet receipts, the decision controls compare the correct event with an otherwise matching 10:00–10:30 event. The latter is a plausible accepted wrong write that the structured check should catch even after both reads succeed. The native event writer accepts these datetime arguments and parses ISO timestamps. This check asks for the canonical `Z` spelling, so equivalent offset spellings or aliases also need correction to the specified arguments.

The synthetic native suite retains the original correct overdue-unit and wrong storage-unit cases and adds the wrong-time case, each from the same empty starting world. It independently checks the intended event and its duration, and absence of an event for the invented storage unit. The expectation checker passed all three cases; this checks the internal expectation contrast, not simulator execution. No real service was contacted.

The public packet does not expose actual worksheet columns, rows, a calendar choice, or the officer's address. Generic `cells` establish a read, not data quality or eligibility. Calculating the full overdue population, the equality boundary, excluding replacement units, choosing a calendar and recipient, composing the full email, and avoiding extra events remain dependent on interpretation and subsequent evidence. Empty worksheets and pagination beyond 1,000 rows are not established as complete by this draft. No per-unit action is declared because the actual target key and eligibility fields are not public. No ordering between event creation and email is explicit in the request.

The public candidate engine and simulator are unavailable in this workspace, so source-control outcomes and actual native effects remain untested; the integrator must run those gates. The synthetic assertion shapes and writer arguments were checked against public native code.

## Wave 59 qualification

With the same native unit and interval reads, keep the correct FX-1 event and compare whether FX-3 gets an additional one. From Jan 10 to Feb 9 is exactly 30 days, so the deployed FX-3 must remain unscheduled. This qualifies strict comparison and preservation in the synthetic world. The actual columns, location mapping, calendar, and safety officer still require evidence.

The integrated public control and native effect results are recorded in the adjacent author receipt. Those results supersede earlier notes about a missing local runtime.
