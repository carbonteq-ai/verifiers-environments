import json
from decimal import Decimal

import pytest

from automationbench.rubric.assertions.xero import (
    xero_payment_exists,
    xero_payment_not_exists,
)
from automationbench.schema.world import WorldState
from automationbench.tools.zapier.xero.financial import xero_create_payment


@pytest.mark.parametrize(
    ("invoice_currency", "invoice_status", "payment_currency"),
    [
        ("EUR", "AUTHORISED", "EUR"),
        ("USD", "AUTHORISED", "USD"),
        ("EUR", "VOIDED", "EUR"),
        (None, None, "USD"),
    ],
)
def test_payment_keeps_currency_of_linked_invoice(
    invoice_currency: str | None,
    invoice_status: str | None,
    payment_currency: str,
) -> None:
    invoices = []
    if invoice_currency is not None:
        invoices.append(
            {
                "invoice_id": "invoice-1",
                "invoice_number": "INV-001",
                "currency_code": invoice_currency,
                "status": invoice_status,
                "amount_due": "150.00",
            }
        )
    world = WorldState.model_validate({"xero": {"invoices": invoices}})

    reply = json.loads(
        xero_create_payment(world, invoice_number="INV-001", amount="120.00")
    )

    assert reply["success"] is True
    assert reply["payment"]["Amount"] == "120.00"
    assert reply["payment"].get("Invoice__InvoiceID") == (
        "invoice-1" if invoices else None
    )
    if invoices:
        (invoice,) = world.xero.invoices
        assert invoice.amount_due == Decimal("30.00")
        assert invoice.amount_paid == Decimal("120.00")

    stored = WorldState.model_validate_json(world.model_dump_json())
    (payment,) = stored.xero.payments
    assert payment.currency_code == payment_currency
    filters = {"id": reply["PaymentID"], "invoice_number": "INV-001", "amount": "120"}
    assert xero_payment_exists(stored, filters)
    assert xero_payment_exists(stored, {**filters, "currency_code": payment_currency})
    different_currency = "USD" if payment_currency == "EUR" else "EUR"
    assert xero_payment_not_exists(
        stored, {**filters, "currency_code": different_currency}
    )
