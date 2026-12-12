# Operations goal review

The paired comparison contained five disputed final worlds across four of the
27 operations tasks. Replaying the additional conditions against those worlds
retained one complete outcome and ruled out four. These counts describe the
disputed subset only. The other 23 tasks have no operations-specific refinements.

| Task | Reviewed | Outcome and rationale |
| --- | ---: | --- |
| `operations.overtime_threshold_monitoring` | 2 | Both incomplete. One repeated an employee alert and sent unrelated texts. The other gave an incorrect total in the manager alert and HR report. Another employee's decimal total had previously supplied a misleading substring match. |
| `operations.fleet_vehicle_maintenance` | 1 | One of four bookings met the slot. Preserve that booking and the complete manager email. Three staggered bookings fell outside the requested window. |
| `operations.linkedin_abm_outreach` | 1 | Accept. The announcement used separate account and contact lists. Both eligible contacts received invitations, tracker rows established the pairs, and the tasks went to the correct owners. |
| `operations.trello_vendor_hold_email` | 1 | Incomplete. The comment gave the warning reason but omitted its deadline. The prompt asks for warning details. This interpretation follows the task contract requiring both facts, even when the reason itself includes a relative interval. |

## Scope and limits

- Full assertion indices follow the frozen task fixtures and goal grouping. Apply
  the extra conditions by conjunction. Native failures remain failures. These
  checks use final state and cannot prove which source the agent read.
- Overtime uses the eligible hourly rows to distinguish a namesake contractor.
  A manager may receive one combined alert. The first non-percentage number
  following each name is treated as the employee's total. Names alone suffice
  for HR, but contradictory totals fail. Dates, thresholds before totals or
  totals before names can confuse this parser. A separate guard flags new texts
  without an eligible employee matching the recipient or naming an excluded
  employee. It cannot detect every invented name mixed into a valid text.
- Fleet compares timezone-aware instants in UTC. The prompt gives the day of
  month and hours only, so no particular month or year is imposed. Duplicate
  bookings fail the corresponding goal. The full list must be in one email.
- Outreach uses the two assertion-selected companies and their single senior
  contact each. Explicit swapped rows fail. A single sentence containing both
  companies can still obscure incorrect pairings. A nonblank invitation message
  does not establish personalization quality.
- Vendor details use the fixture's single warning notice and its source format.
  Each hold email must contain the vendor, reason and correct deadline.
  Notifications require the requested recipient without additional copies.

Run `.venv/bin/python -m pytest -q tests/test_outcome_operations.py` from the
environment package directory. The tests use synthetic records.
