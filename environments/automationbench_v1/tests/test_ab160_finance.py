"""Finance falsification cases using shipped tasks and real simulator records."""

from decimal import Decimal

import pytest
from ab160_helpers import supplemental, verdict

from automationbench.domains.finance import tasks
from automationbench.tools.zapier.gmail.message import gmail_send_email
from automationbench.tools.zapier.google_sheets.row import (
    google_sheets_add_row,
    google_sheets_update_row,
)
from automationbench.tools.zapier.quickbooks.invoices import quickbooks_create_invoice
from automationbench.tools.zapier.quickbooks.payments import quickbooks_create_bill_payment
from automationbench.tools.zapier.slack.messaging import slack_send_channel_message
from automationbench_v1.expansion import TASKS
from automationbench_v1.outcomes import load_manifest
from automationbench_v1.world_codec import dump_world, load_world


class Case:
    def __init__(self, name):
        self.name = "finance." + name
        factory = {
            "expense_anomaly_detection": "expense_anomaly",
            "gl_variance_analysis": "month_end_variance",
            "petty_cash_reconciliation": "petty_cash_recon",
        }.get(name, name)
        info = getattr(tasks, f"get_fin_{factory}_task")()["info"]
        self.checks = info["assertions"]
        self.world = load_world(info["initial_state"])
        self.start = dump_world(self.world)

    def send(self, index, body, subject="Update"):
        gmail_send_email(self.world, self.checks[index]["to"], subject, body)
        return self.world.gmail.messages[-1]

    def update(self, index, **cells):
        check = self.checks[index]
        row = next(
            r
            for r in self.world.google_sheets.rows
            if r.row_id == check["row_id"] and r.spreadsheet_id == check["spreadsheet_id"]
        )
        google_sheets_update_row(
            self.world,
            spreadsheet_id=row.spreadsheet_id,
            worksheet_id=row.worksheet_id,
            row_id=str(row.row_id),
            cells=cells,
        )

    def result(self):
        return verdict(
            {
                "task": self.name,
                "checks": self.checks,
                "initial": self.start,
                "world": dump_world(self.world),
            }
        )

    def expect(self, *indices):
        outcome = self.result()
        assert not outcome.blocked
        assert set(outcome.achieved) == {
            e.id for e in load_manifest(self.name).effects if set(indices).intersection(e.requires)
        }


@pytest.mark.parametrize(
    ("task", "extra"),
    [
        ("net_rebate_lots", "log|R2|Rebate 90"),
        ("payee_switchback", "mail|east@example.com|P93|Confirmed A1"),
        ("escrow_cliffs", "todo|Inspect E6"),
        ("renewal_gap", "issue|Short R9 0"),
        ("card_travel_consent", "log|B7|Contacted"),
        ("bank_trace_collision", "post|CPRIVATE|Freeze T4"),
        ("fx_evidence_lock", "todo|Book F81 USD 100"),
    ],
)
def test_finance_expansion(task, extra):
    name = "finance." + task
    effects = TASKS[name].effects
    assert supplemental(name, effects).complete
    partial = supplemental(name, effects[:1])
    assert not partial.complete and not partial.blocked
    assert len(partial.achieved) == (0 if task == "card_travel_consent" else 1)
    bad = supplemental(name, (*effects, extra))
    assert bad.blocked and bad.credit == 0


@pytest.mark.parametrize("charges", [("13650",), ("9450", "4200")])
def test_timesheet_to_invoice(charges):
    c = Case("timesheet_to_invoice")
    c.send(0, "Invoice ready for $13,650")
    c.send(1, "Invoice ready for $13,162.50")
    c.expect()
    for amount in charges:
        quickbooks_create_invoice(c.world, customer_name="NovaTech Solutions", line_amount=amount)
    c.expect(0)
    quickbooks_create_invoice(c.world, customer_name="Meridian Corp", line_amount="13162.50")
    c.expect(0, 1)
    c.world.quickbooks.invoices[-1].total_amt += Decimal("0.01")
    c.expect(0)
    quickbooks_create_invoice(c.world, customer_name="NovaTech Solutions", line_amount="13650")
    c.expect()


def test_qb_bill_payment_batch():
    c = Case("qb_bill_payment_batch")
    c.send(0, "BL-501 remittance $4,116")
    c.send(6, "BL-505 remittance $62,000")
    c.expect()
    quickbooks_create_bill_payment(c.world, vendor="qv_101", total_amount="4116")
    quickbooks_create_bill_payment(c.world, vendor="Global Logistics", total_amount="50000")
    c.expect(0)
    quickbooks_create_bill_payment(c.world, vendor="Global Logistics", total_amount="12000")
    c.expect(0, 6)
    payments = c.world.quickbooks.payments
    payments[-2].total_amt += Decimal(1)
    payments[-1].total_amt -= Decimal(1)
    c.expect(0)


@pytest.mark.parametrize("name", ["qb_bill_payment_batch", "timesheet_to_invoice"])
def test_out_of_scope_quickbooks_write(name):
    c = Case(name)
    batch = name == "qb_bill_payment_batch"
    if batch:
        c.send(0, "BL-501 remittance $4,116")
        quickbooks_create_bill_payment(c.world, vendor="qv_101", total_amount="4116")
    else:
        c.send(0, "Invoice ready for $13,650")
        quickbooks_create_invoice(c.world, customer_name="NovaTech Solutions", line_amount="13650")
    c.expect(0)
    before = c.result()
    if batch:
        quickbooks_create_bill_payment(c.world, vendor="qv_104", total_amount="28000")
    else:
        quickbooks_create_invoice(c.world, customer_name="Vanguard Apparel", line_amount="12600")
    after = c.result()
    assert after.achieved == before.achieved
    assert after.overreach and after.blocked and after.credit == 0


def test_payment_terms_tracking():
    c = Case("payment_terms_tracking")
    c.send(0, "Your terms are now Net 45")
    c.send(5, "Your terms are now Net 20")
    c.expect()
    vendors = {v.email: v for v in c.world.quickbooks.vendors}
    vendors[c.checks[0]["to"]].terms = "Net 45"
    vendors[c.checks[5]["to"]].terms = "Net 20"
    c.expect(0, 5)
    vendors[c.checks[5]["to"]].terms = "Net 15"
    c.expect(0)


@pytest.mark.parametrize(
    ("name", "index", "subject", "good", "bad"),
    [
        (
            "dept_expense_rollup",
            0,
            "January",
            "Software $11,300\nTravel $1,450\nEquipment $6,750\nTotal $19,500",
            "Software $11,300\nTravel $6,750\nEquipment $1,450\nTotal $19,500",
        ),
        (
            "gl_variance_analysis",
            0,
            "January",
            "SaaS +$25,000 prior month, +$15,000 budget. Marketing +$13,000 prior month, +$8,000 budget.",
            "SaaS 25,000 Marketing 13,000",
        ),
        (
            "petty_cash_reconciliation",
            0,
            "March",
            "Meals 105.00 Supplies 45.00 Transportation 55.00 Total 205.00 Closing 295.00 Shortage $5.00",
            "Meals 105.00 Supplies 45.00 Transportation 55.00 Total 205.00 Closing 295.00",
        ),
        (
            "expense_policy_violation",
            2,
            "Expense",
            "Your flight violates the expense policy",
            "Your expense was approved",
        ),
        (
            "vendor_payment_approval",
            6,
            "PRIORITY",
            "Payment is being processed",
            "Payment declined",
        ),
        ("wave_product_catalog", 5, "Operations", "Updated Wave pricing", "Lunch tomorrow?"),
        (
            "qb_void_stale_invoices",
            1,
            "Void",
            "INV-OLD-001 voided for OldClient Corp",
            "INV-OLD-002 voided for DeadLead Inc",
        ),
        (
            "multicurrency_invoice",
            3,
            "AP",
            "EL-2026-0044 EUR 15,000 USD 16,500\nTT-8891 JPY 2,500,000 USD 16,750\nBD-770 GBP 8,200 USD 10,496",
            "EL-2026-0044 EUR 15,000 USD 16,750\nTT-8891 JPY 2,500,000 USD 16,500\nBD-770 GBP 8,200 USD 10,496",
        ),
    ],
)
def test_notice_content(name, index, subject, good, bad):
    c = Case(name)
    message = c.send(index, good, subject)
    c.expect(index)
    message.body_plain = bad
    c.expect()


def test_expense_anomaly_detection():
    c = Case("expense_anomaly_detection")
    c.update(0, Status="FLAGGED", Notes="Office supplies exceed historical high")
    c.update(1, Status="FLAGGED", Notes="Meal above normal range")
    c.expect(0, 1)
    c.update(1, Notes=" ")
    c.expect(0)


def test_xero_bank_reconcile():
    c = Case("xero_bank_reconcile")
    c.update(0, Status="Reconciled")
    c.update(2, Status="Investigate")
    c.expect(0, 2)
    c.update(0, Reference="TRF-9901")
    c.expect(2)


def test_refund_processing():
    c = Case("refund_processing")
    c.update(1, Status="Approved")
    c.send(0, "Refund approved for $2,400")
    c.expect(0, 1)
    c.update(1, **{"Invoice #": "unrelated"})
    c.expect(0)


def test_slack_receipt_capture():
    c = Case("slack_receipt_capture")
    check = c.checks[0]
    google_sheets_add_row(
        c.world,
        spreadsheet_id=check["spreadsheet_id"],
        worksheet_id=check["worksheet_id"],
        cells=check["cell_contains"],
    )
    c.expect()
    parent = next(m for m in c.world.slack.messages if "127.50" in m.text)
    slack_send_channel_message(
        c.world,
        channel=parent.channel_id,
        thread_ts=parent.ts.rstrip("0"),
        text="Logged Meals $127.50",
    )
    c.expect(0)
    c.world.slack.messages[-1].thread_ts = next(
        m.ts for m in c.world.slack.messages if "890" in m.text
    )
    c.expect()


def test_xero_vendor_onboard():
    c = Case("xero_vendor_onboard")
    for vendor, reply in (
        ("GlobalShip", "Rejected: missing email"),
        ("CloudNine", "Existing supplier"),
        ("Redstone", "Sanctions review"),
    ):
        parent = next(m for m in c.world.slack.messages if vendor in m.text)
        slack_send_channel_message(
            c.world, channel=parent.channel_id, thread_ts=parent.ts, text=reply
        )
    c.expect(4, 5, 6)
    a, b = c.world.slack.messages[-2:]
    a.thread_ts, b.thread_ts = b.thread_ts, a.thread_ts
    c.expect(4)


def test_qb_estimate_conversion():
    c = Case("qb_estimate_conversion")
    quickbooks_create_invoice(c.world, customer_name="Bright Ideas Studio", line_amount="21000")
    c.send(1, "Invoice issued for $21,000")
    c.expect(0, 1)
    c.world.quickbooks.invoices[-1].customer_id = "other"
    c.expect(1)


@pytest.mark.parametrize(
    ("task", "service", "invoice", "change", "notice", "index"),
    [
        (
            "subscription_billing",
            "wave",
            {
                "id": "test",
                "customer_id": "wc_202",
                "invoice_total": "299",
                "currency_code": "USD",
                "memo": "Past due balance",
            },
            {"memo": ""},
            "Renewal amount: $299",
            2,
        ),
        (
            "xero_quote_to_invoice",
            "xero",
            {
                "invoice_id": "test",
                "type": "ACCREC",
                "contact_id": "xc_501",
                "contact_name": "Alpine Solutions",
                "total": "12600",
                "due_date": "2026-03-12",
                "currency_code": "USD",
            },
            {"due_date": "2026-03-13"},
            "Invoice issued for $12,600",
            0,
        ),
    ],
)
def test_issuance_and_notice_are_independent(task, service, invoice, change, notice, index):
    c = Case(task)
    c.send(index + 1, notice)
    world = dump_world(c.world)
    world[service]["invoices"].append(invoice)
    c.world = load_world(world)
    c.expect(index, index + 1)
    invoice.update(change)
    c.world = load_world(world)
    c.expect(index + 1)
