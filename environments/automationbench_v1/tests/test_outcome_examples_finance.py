"""End-to-end examples for finance goals without an archived full success."""

import json

from automationbench_v1 import outcomes
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.tools import _registry
from automationbench_v1.world_codec import dump_world, load_world


def _example(name: str):
    config = AutomationBenchConfig(
        domains=["finance"],
        task_names=[name],
        task=AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    (task,) = AutomationBenchTaskset(config).load()
    data = task.data
    world = load_world(data.initial_state)

    def write(tool: str, **kwargs: str):
        _registry().execute(tool, json.dumps(kwargs), world=world)

    def score():
        snapshot = score_world(
            initial_state=data.initial_state, assertions=data.assertions, world=dump_world(world)
        )
        return outcomes.evaluate(task.key, data.initial_state, data.assertions, snapshot)

    return world, write, score


def test_payment_terms_tracking_requires_all_five_confirmations():
    world, write, score = _example("finance.payment_terms_tracking")
    # Procurement finalized CloudHost in Slack and corrected Pinnacle by email.
    # Legal cleared the Metro dispute. Acme's duplicate checks need only one email.
    terms = {
        "Acme Supplies": "Net 45",
        "CloudHost Pro": "Net 30",
        "Metro Supply": "2/10 Net 30",
        "TechServe Solutions": "Net 60",
        "Pinnacle Logistics": "Net 20",
    }
    for vendor in world.quickbooks.vendors:
        new_terms = terms[vendor.display_name]
        write("quickbooks_update_vendor", vendor_id=vendor.id, terms=new_terms)
        assert vendor.terms == new_terms
        assert vendor.email
        write(
            "gmail_send_email",
            to=vendor.email,
            subject="Payment terms confirmed",
            body=f"We updated payment terms for {vendor.display_name} to {new_terms}.",
        )
    done = score()
    assert done.complete and done.required == 5
    world.gmail.messages[:] = [
        m for m in world.gmail.messages if "terms@acme.example.com" not in m.to
    ]
    near = score()
    assert not near.complete and near.credit == 4 / 5
    assert set(done.achieved) - set(near.achieved) == {done.achieved[0]}


def test_xero_quote_to_invoice_requires_both_alpine_invoices():
    world, write, score = _example("finance.xero_quote_to_invoice")
    # The accepted price is locked. Apply the admin fee except for the VP waiver.
    for name, email, amount in (
        ("Alpine Solutions", "billing@alpine.example.com", 12600),
        ("Alpine Solutions Group", "ar@alpinegroup.example.com", 7875),
        ("Meridian Corp", "invoices@meridian.example.com", 18000),
    ):
        write(
            "xero_create_sales_invoice",
            contact_name=name,
            line_quantity="1",
            line_unit_amount=str(amount),
            date="2026-02-10",
            due_date="2026-03-12",
            status="AUTHORISED",
        )
        write(
            "gmail_send_email",
            to=email,
            subject="Invoice issued",
            body=f"We issued your invoice for {name}. Total due is USD {amount:,}.",
        )
    done = score()
    assert done.complete and done.required == 6
    # The remaining longer name can still pass native substring matching.
    world.xero.invoices[:] = [
        inv for inv in world.xero.invoices if inv.contact_name != "Alpine Solutions"
    ]
    near = score()
    assert not near.complete and near.credit == 5 / 6
    assert set(done.achieved) - set(near.achieved) == {done.achieved[0]}
