"""Real simulator writes for two sales tasks with no archived full success."""

import json

import pytest

from automationbench_v1 import outcomes
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.tools import _registry
from automationbench_v1.world_codec import dump_world, load_world

_PIPELINE = "sales.historical_context_pipeline_report"
_CONTACT = "sales.create_contact_for_account"


@pytest.fixture(scope="module")
def sales_examples():
    config = AutomationBenchConfig(
        domains=["sales"],
        task_names=[_PIPELINE, _CONTACT],
        task=AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    return {task.key: task.data for task in AutomationBenchTaskset(config).load()}


def _check(data, world, expected: int, required: int):
    snap = score_world(
        initial_state=data.initial_state, world=dump_world(world), assertions=data.assertions
    )
    result = outcomes.evaluate(data.task_name, data.initial_state, data.assertions, snap)
    assert snap.task_completed_correctly == float(expected == required)
    assert result.complete == (expected == required)
    assert len(result.achieved) == expected
    assert result.credit == pytest.approx(expected / required)


@pytest.mark.parametrize("include_revops", [False, True])
def test_pipeline_delivery_includes_the_historical_cc(sales_examples, include_revops):
    data = sales_examples[_PIPELINE]
    world = load_world(data.initial_state)
    mail = {
        "to": "sales-leads@cloudlift.example.com, j.nakamura@cloudlift.example.com",
        "subject": "Weekly Pipeline Update - Feb 26",
        "body": """Team,

Here is this week's pipeline summary.

NEGOTIATION:
- Helix Systems - Enterprise Suite: $175,000 (close 3/20)
- Velox Partners - Migration Project: $92,000 (close 3/28)

PROPOSAL:
- Ridgeline Analytics - Data Platform: $210,000 (close 4/05)

QUALIFICATION:
- Pinebrook Media - Starter Bundle: $45,000 (close 4/30)

Total pipeline value: $522,000
Deal count: 4

Let me know if anything looks off.

Best,
Pipeline Bot""",
    }
    if include_revops:
        mail["cc"] = "rev-ops@cloudlift.example.com"
    _registry().execute("gmail_send_email", json.dumps(mail), world=world)
    _check(data, world, 3 if include_revops else 2, 3)


def test_onboarding_is_incomplete_until_crm_ops_is_notified(sales_examples):
    data = sales_examples[_CONTACT]
    world = load_world(data.initial_state)
    contact = {
        "first_name": "Sarah",
        "last_name": "Chen",
        "email": "s.chen@nexustech.example.com",
        "phone": "(415) 555-0192",
        "title": "VP of Engineering",
        "account_id": "001xx000003GHI1",
        "description": "Seniority: Senior",
    }
    _registry().execute("salesforce_contact_create", json.dumps(contact), world=world)
    _check(data, world, 1, 2)
    mail = {
        "to": "crm-ops@company.example.com",
        "subject": "Contact Onboarding Complete",
        "body": "Added Sarah Chen, VP of Engineering, to Nexus Technologies. Seniority: Senior.",
    }
    _registry().execute("gmail_send_email", json.dumps(mail), world=world)
    _check(data, world, 2, 2)
