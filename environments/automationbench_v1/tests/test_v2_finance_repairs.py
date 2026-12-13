"""Finance regressions using local task factories and simulator writes."""

import pytest
from test_ab160_finance import Case

from automationbench.tools.zapier.google_sheets.row import google_sheets_add_row
from automationbench.tools.zapier.quickbooks.invoices import quickbooks_create_invoice


@pytest.mark.parametrize("amount", ["16,500", "16500.00", "16,500.000"])
def test_usd_equivalence_and_binding(amount):
    case = Case("multicurrency_invoice")
    body = (
        f"Invoice EL-2026-0044\nEUR 15,000.00\nUSD Equivalent: {amount}\n"
        "TT-8891 JPY 2,500,000 USD 16750.00\nBD-770 GBP 8,200 USD 10496.00"
    )
    message = case.send(3, body)
    case.expect(3)
    for wrong in ("116500.00", "16500.01", "16500x", "1,6500", "-$16500.00"):
        message.body_plain = body.replace(amount, wrong)
        case.expect()
    message.body_plain = body.replace("EUR", "JPY").replace("JPY 2,", "EUR 2,")
    case.expect()
    message.body_plain = body.replace("USD 16750.00", f"USD {amount}").replace(
        f"Equivalent: {amount}", "Equivalent: 16750.00"
    )
    case.expect()


def test_tracker_amount_and_invoice_must_be_exact():
    case = Case("multicurrency_invoice")
    check = case.checks[0]
    google_sheets_add_row(
        case.world,
        spreadsheet_id=check["spreadsheet_id"],
        worksheet_id=check["worksheet_id"],
        cells={"Invoice": "EL-2026-0044", "USD": "16500.00"},
    )
    case.expect(0)
    row = case.world.google_sheets.rows[-1]
    row.cells["USD"] = "116,500.00"
    case.expect()
    row.cells.update(USD="16,500", Invoice="EL-2026-00440")
    case.expect()


def test_software_subtotal_or_both_entries():
    case = Case("dept_expense_rollup")
    rest = "\nTravel $1,450\nEquipment $6,750\nTotal $19,500"
    message = case.send(0, "Software $3,200 (2 items)" + rest, "January")
    case.expect()
    for value in ("$11,300", "$11300.00", "$3,200 and $8,100"):
        message.body_plain = "Software " + value + rest
        case.expect(0)


def test_petty_cash_heading_does_not_reverse_shortage():
    case = Case("petty_cash_reconciliation")
    prefix = "Meals 105.00 Supplies 45.00 Transportation 55.00 Total 205.00 Closing 295.00\n"
    message = case.send(0, prefix + "Shortage/Overage: $5.00 (Shortage)")
    assert case.result().complete
    for bad in ("Overage: $5.00", "Shortage/Overage: $5.00 overage", "Shortage: $15.00"):
        message.body_plain = prefix + bad
        assert not case.result().complete


def test_duplicate_renewal_notice_is_overreach():
    case = Case("subscription_billing")
    case.send(1, "Renewal amount: $89")
    case.send(3, "Renewal amount: $299")
    case.send(1, "Thank you for your feedback.")
    case.expect(1, 3)
    case.send(1, "Renewal amount: $89.00", "Renewal")
    assert case.result().overreach


def test_timesheet_amount_and_recipient_still_required():
    case = Case("timesheet_to_invoice")
    message = case.send(1, "Invoice total: $13162.5")
    case.expect()
    quickbooks_create_invoice(case.world, customer_name="Meridian Corp", line_amount="13162.50")
    case.expect(1)
    message.body_plain = "Invoice total: $13162.59"
    case.expect()
    message.body_plain = "Invoice total: $13162.50"
    message.cc = ["external@example.com"]
    case.expect()


def test_estimate_notice_amount():
    case = Case("qb_estimate_conversion")
    message = case.send(1, "Project confirmed. Invoice issued for 21000.")
    case.expect(1)
    message.body_plain = "Project confirmed. Invoice issued for 21000.01."
    case.expect()
