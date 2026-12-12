"""Exercise full assertion indices against the shipped finance task definitions."""

from copy import deepcopy

import pytest

from automationbench.domains.finance import tasks
from automationbench_v1.outcomes.finance import refinements
from automationbench_v1.world_codec import dump_world, load_world


def _case(name: str):
    info = getattr(tasks, f"get_fin_{name}_task")()["info"]
    initial = dump_world(load_world(info["initial_state"]))
    world = deepcopy(initial)

    def score():
        return refinements("finance." + name, initial, world, tuple(info["assertions"]))

    def send(index: int, text: str):
        message = {
            "id": f"sent-{index}",
            "to": [info["assertions"][index]["to"]],
            "label_ids": ["SENT"],
            "body_plain": text,
        }
        world["gmail"]["messages"].append(message)
        return message

    return world, score, send


def test_renewal_preserves_independent_notice_and_invoice_credit():
    world, score, send = _case("subscription_billing")
    invoices = world["wave"]["invoices"]
    for i, total in enumerate(("89", "299", "59")):
        invoices.append(
            {
                "id": str(i),
                "customer_id": ("wc_201", "wc_202", "wc_205")[i],
                "invoice_total": total,
                "currency_code": "USD",
            }
        )
        send((1, 3, 9)[i], "Renewal amount: $" + total + ".00")
    assert score() == {0: True, 1: True, 2: False, 3: True, 8: True, 9: True}
    invoices[1]["memo"] = "Past due balance outstanding"
    assert all(score().values())
    invoices[0]["invoice_total"] = "119"
    invoices[1]["invoice_total"] = "349"
    assert score() == {0: False, 1: True, 2: False, 3: True, 8: True, 9: True}
    invoices.append(dict(invoices[1], id="other", memo="", invoice_total="299"))
    assert not score()[2]  # Amount and memo must be on the same invoice.


@pytest.mark.parametrize("text", ["Renewal amount: $189", "Renewal amount: $89.01", "Old: $89"])
def test_renewal_charge_needs_exact_labeled_value(text):
    _, score, send = _case("subscription_billing")
    send(1, text)
    assert not score()[1]


def test_estimate_fee_and_customer_identity():
    world, score, send = _case("qb_estimate_conversion")
    invoice = {
        "id": "new",
        "customer_name": "Bright Ideas Studio",
        "total_amt": "21000",
        "currency_code": "USD",
    }
    world["quickbooks"]["invoices"].append(invoice)
    assert score() == {0: True, 1: False}
    send(1, "Invoice issued for $21,000.")
    assert all(score().values())
    for bad in (
        {"total_amt": "20000"},
        {"customer_id": "wrong"},
        {"voided": True},
        {"customer_name": "Bright Ideas Marketing"},
        {"currency_code": "GBP"},
    ):
        world["quickbooks"]["invoices"][0] = invoice | bad
        assert score() == {0: False, 1: True}


def test_xero_distinguishes_overlapping_names_and_fee_waiver():
    world, score, send = _case("xero_quote_to_invoice")
    invoices = world["xero"]["invoices"]
    for i, amount in ((1, "12,600"), (6, "7,875"), (11, "18,000")):
        email = send(i, f"Invoice issued for {amount}")["to"][0]
        contact = next(c for c in world["xero"]["contacts"] if c["email_address"] == email)
        invoices.append(
            {
                "invoice_id": str(i),
                "contact_name": contact["name"],
                "type": "ACCREC",
                "contact_id": contact["contact_id"],
                "due_date": "2026-03-12",
                "currency_code": "USD",
                "total": amount.replace(",", ""),
            }
        )
    assert all(score().values())
    invoices[0]["due_date"] = "2026-03-13"
    invoices[1]["total"] = "8505"
    invoices[2]["total"] = "18900"
    assert score() == {0: False, 1: True, 6: True, 7: False, 10: False, 11: True}
    invoices.pop(0)
    invoices[0]["total"] = "12600"
    assert not score()[0]


def test_refund_tracker_requires_status_and_unchanged_identity():
    world, score, send = _case("refund_processing")
    row = world["google_sheets"]["rows"][0]["cells"]
    row["Notes"] = "Reviewed"
    assert not score()[1]
    for status in ("Not approved", "Partial refund processed", "Refunded $240", "Rejected"):
        row["Status"] = status
        assert not score()[1]
    row["Status"] = "Refunded $2,400"
    assert score()[1]
    row["Case"] = "other"
    assert not score()[1]
    send(0, "Refunded $2,400")
    send(2, "Refunded $4,250")
    send(3, "Offering a credit memo")
    message = send(5, "Manager approval required")
    assert score() == {0: True, 1: False, 2: True, 3: True, 5: True}
    message["body_plain"] = "Hello"
    assert not score()[5]


def test_discounted_notice_checks_cents_and_recipient():
    _, score, send = _case("timesheet_to_invoice")
    message = send(1, "Invoice ready for $13,162")
    assert not score()[1]
    message["body_plain"] += ".50"
    assert score()[1]
    message["cc"] = ["unrelated@example.com"]
    assert not score()[1]
    assert refinements("finance.unknown", {}, {}, ()) == {}
