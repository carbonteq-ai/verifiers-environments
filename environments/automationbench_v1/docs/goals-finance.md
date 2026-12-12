# Finance outcome review

All three disputed finance rollouts were for `finance.subscription_billing`.
All three passed native completion. Replaying the saved worlds through
`score_world` and `outcomes.evaluate` gave these results. Indices refer to
the complete zero-based assertion sequence, including negative assertions.

| Cases | Disposition | Achieved |
| ---: | --- | ---: |
| 1 | Invoice 0 used the regular rate instead of the negotiated rate. Invoice 2 ignored the grandfather clause and omitted the late notice. | 4/6 |
| 2 | Invoice 2 charged the correct rate but omitted the required late notice. | 5/6 each |

All nine customer notices retained credit. The amount and late notice must
appear on the same new Wave invoice for the correct customer. The initial
subscription row determines whether the late notice is required. The notice
email must state the labeled renewal amount. These checks assess the result
regardless of which lookups preceded it.

## Additional coverage

The opt-in module adds conditions to 21 existing positive assertions across
five tasks. It leaves the group boundaries and native scores unchanged.

| Task | Invoice or tracker indices | Notice indices | Additional requirements |
| --- | --- | --- | --- |
| `subscription_billing` | 0, 2, 8 | 1, 3, 9 | Wave identity, final rate and required late memo |
| `qb_estimate_conversion` | 0 | 1 | Exact customer and total including the project fee |
| `xero_quote_to_invoice` | 0, 7, 10 | 1, 6, 11 | Exact contact, sales invoice, 30-day due date and total including the fee or waiver |
| `refund_processing` | 1 | 0, 2, 3, 5 | Changed affirmative status on the original case, retained invoice and amount, correct refund amounts or credit memo and approval language |
| `timesheet_to_invoice` | — | 0, 1 | Exact totals including the discounted cents |

The invoice checks use the expected charge from the paired notice assertion,
independent of actual email delivery. They accept a new matching USD invoice
and do not independently penalize additional invoices. A name-only QuickBooks
invoice can qualify when the full customer name matches. A conflicting ID
fails. A tracker status such as approved records a decision and cannot prove
a QuickBooks payment. The timesheet groups only cover notices, leaving actual
invoice creation unverified.

Messages must be newly sent directly to the customer alone. Plain-text
patterns can miss alternate wording or formatting, and can accept misleading
or negated claims containing the required words. Amount matching retains
native punctuation requirements. Other finance tasks get no extra conditions
from this module.

Run `.venv/bin/python -m pytest -q tests/test_outcome_finance.py` from the
environment package. Tests use the shipped task definitions and synthetic
outcomes. They require no stored rollout data.
