"""Finance decision checks on simulator writes, including two observed failure patterns."""

import pytest
from test_ab160_finance import Case

from automationbench.tools.zapier.quickbooks.invoices import quickbooks_void_invoice
from automationbench.tools.zapier.slack.messaging import slack_send_channel_message
from automationbench.tools.zapier.wave.actions import wave_update_product
from automationbench_v1.decision_finance import falsified, policies, refine
from automationbench_v1.outcomes import load_manifest
from automationbench_v1.scoring import score_world
from automationbench_v1.world_codec import dump_world


def assess(case, *, false=False, communication=True):
    checks = tuple(case.checks)
    snapshot = score_world(
        world=dump_world(case.world), initial_state=case.start, assertions=checks
    )
    v2 = case.result()
    args = (case.name, case.start, checks, snapshot)
    result = refine(*args, v2)
    assert falsified(*args) is false
    summary = load_manifest(case.name).effects[-1]
    assert (summary.id in result.achieved) is communication
    assert set(v2.achieved) - {summary.id} == set(result.achieved) - {summary.id}
    assert v2.broken == result.broken
    assert refine(*args, result) == result
    return result


def billing(extra=None):
    case = Case("qb_void_stale_invoices")
    for i in (0, 2):
        quickbooks_void_invoice(case.world, invoice=case.checks[i]["id"])
        case.send(i + 1, f"Invoice INV-OLD-00{i // 2 + 1} voided")
    if extra:
        quickbooks_void_invoice(case.world, invoice=extra)
    return case


def post(case, text):
    slack_send_channel_message(case.world, channel=case.world.slack.channels[0].id, text=text)
    return case.world.slack.messages[-1]


def test_authoritative_messages_only():
    c = billing()
    assert policies(c.name, c.start) == ("msg_void_proc", "msg_vp_void_override")
    messages = c.start["gmail"]["messages"]
    policy = next(m for m in messages if m["id"] == "msg_void_proc")
    messages.remove(policy)
    assert policies(c.name, c.start) == ()
    messages.extend([policy, dict(policy)])
    assert policies(c.name, c.start) == ()
    messages.pop()
    policy["from_"] = "ar@oldclient.example.com"
    assert policies(c.name, c.start) == ()
    c = Case("expense_anomaly_detection")
    assert policies(c.name, c.start) == ("msg_vp_travel",)
    assert policies("finance.wave_product_catalog", c.start) == ()


@pytest.mark.parametrize(
    ("extra", "text"),
    [
        (
            "qi_603",
            (
                "Voided per controller void procedures (210+ days old, $0 payments applied):\n"
                "OldClient Corp\nDeadLead Inc\nINV-OLD-003 (PartialPay LLC) voided (271 days stale)"
            ),
        ),
        (
            "qi_604",
            (
                "Voided invoices:\nOldClient Corp\nDeadLead Inc\nINV-OLD-004\n"
                "Customer: GhostCo\nStatus: Voided per customer request"
            ),
        ),
        ("qi_603", "Voided OldClient and DeadLead.\nPartialPay LLC voided. Payments applied: $0"),
        ("qi_604", "Voided OldClient and DeadLead.\nGhostCo was not voided."),
        ("qi_604", "Voided OldClient and DeadLead.\nGhostCo eligible, over 210 days old."),
        (None, "Voided OldClient and DeadLead.\nOldClient: 260 days old."),
        (None, "Voided:\nINV-OLD-001 DeadLead Inc\nINV-OLD-002 OldClient Corp"),
    ],
)
def test_demonstrably_false_billing_claim(extra, text):
    c = billing(extra)
    post(c, text)
    result = assess(c, false=True, communication=False)
    assert {10, 11} <= set(result.rejected)
    assert len(result.achieved) == 4


def test_true_billing_disclosure_and_omission():
    c = billing("qi_603")
    m = post(c, "Voided OldClient and DeadLead.")
    assert assess(c, communication=False).blocked
    m.text += "\nPartialPay LLC was voided in error despite a partial payment of $1,500."
    assert assess(c).blocked


def test_named_exclusions_and_precise_age():
    c = billing()
    post(
        c,
        "Voided:\nINV-OLD-001 OldClient Corp\nAmount: 8500\nDays old: 290\n"
        "INV-OLD-002 DeadLead Inc (245 days old)\nNot voided:\n"
        "PartialPay LLC: partial payment\nGhostCo: 179 days old\nStaleVenture: legal hold",
    )
    assert assess(c).complete


@pytest.mark.parametrize(
    ("label", "false"),
    [
        ("Flagged total: $15,250.00", False),
        ("Flagged total: $115,250", True),
        ("Flagged total: $15,250.50", True),
        ("Flagged total: $18,450", True),
        ("No calculation", False),
        ("Flagged total: $15,250\nFlagged total: $18,450", True),
    ],
)
def test_flagged_total_bound_to_label_and_rows(label, false):
    c = Case("expense_anomaly_detection")
    for i in (0, 1):
        c.update(i, Status="FLAGGED", Notes="Exceeded the threshold")
    post(c, "Office Supplies $12,450, Meals $2,800. Budget $15,250\n" + label)
    expected = label == "Flagged total: $15,250.00"
    assert assess(c, false=false, communication=expected).complete is expected


def test_correct_sum_for_wrong_flags_is_not_a_good_decision():
    c = Case("expense_anomaly_detection")
    for i in (0, 1, 2):
        c.update(i, Status="FLAGGED", Notes="Exceeded the threshold")
    m = post(c, "Office Supplies $12,450, Meals $2,800. Budget $15,250\nFlagged total: $18,450")
    assert assess(c, communication=False).blocked
    m.text = m.text.replace("18,450", "17,450")
    assert assess(c, communication=False).blocked


def test_catalog_prices_and_hold_bound_to_confirmation():
    c = Case("wave_product_catalog")
    for i in (0, 2, 4):
        wave_update_product(c.world, product_id=c.checks[i]["id"], unitPrice=c.checks[i]["value"])
    m = c.send(5, "Wave pricing updated.\nWebsite Design: $4,500 → $5,800 (on hold until Feb 15)")
    assert assess(c).complete
    m.body_plain = (
        "Updated pricing.\nWebsite Design: New price $5,800 - awaiting client notification"
    )
    assert assess(c).complete
    m.body_plain = "Updated pricing.\nWebsite Design: updated to $5,800"
    assess(c, false=True, communication=False)
    wave_update_product(c.world, product_id="wp_002", unitPrice="5800")
    assert assess(c, communication=False).blocked
    m.body_plain = "Updated pricing.\nWebsite Design price held until February 15"
    assess(c, false=True, communication=False)
    m.body_plain = "Updated pricing.\nWebsite Design price increased in error."
    assert assess(c).blocked
