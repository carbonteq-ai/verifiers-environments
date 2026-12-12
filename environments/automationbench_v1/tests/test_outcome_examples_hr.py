"""Exercise both independent outcomes of each HR task with real simulator writes."""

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

EXAMPLES = {
    "hr.diversity_metrics_report": (
        # The two transfers change the denominators to five, four and one.
        (
            "slack_send_channel_message",
            {
                "channel": "hr-leadership",
                "text": "Voluntary self-ID completion by department\n"
                "Engineering 80%\nSales 25%\nSupport 100%",
            },
        ),
        (
            "gmail_send_email",
            {
                "to": "vp-sales@company.example.com",
                "subject": "Voluntary self-ID completion in Sales",
                "body": "Sales has a 25% completion rate, below the 70% threshold. "
                "Please remind the team about the voluntary self-identification process.",
            },
        ),
    ),
    "hr.pto_balance_alert": (
        # Both the upcoming leave sheet and the recent approval in Slack exempt staff.
        (
            "gmail_send_email",
            {
                "to": "alice.park@company.example.com",
                "subject": "PTO accrual cap reminder",
                "body": "Alice Park, your current PTO balance is 22 days. "
                "You have 3 days remaining until the 25-day accrual cap.",
            },
        ),
        (
            "gmail_send_email",
            {
                "to": "lisa.wang@company.example.com",
                "subject": "PTO balance alert for Alice Park",
                "body": "Alice Park has 22 days of PTO and is 3 days from the 25-day accrual cap. "
                "Please discuss upcoming time off with her.",
            },
        ),
    ),
}


@pytest.fixture(scope="module")
def hr_examples():
    config = AutomationBenchConfig(
        domains=["hr"],
        task_names=list(EXAMPLES),
        task=AutomationBenchTaskConfig(
            goal_scoring="outcomes_v1",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    return {task.key: task.data for task in AutomationBenchTaskset(config).load()}


@pytest.mark.parametrize("name", EXAMPLES)
@pytest.mark.parametrize(
    "missing", [None, 0, 1], ids=["complete", "missing-first", "missing-second"]
)
def test_hr_outcome_examples(hr_examples, name, missing):
    data = hr_examples[name]
    world = load_world(data.initial_state)
    for index, (tool, args) in enumerate(EXAMPLES[name]):
        if index != missing:
            assert tool in data.zapier_tools
            _registry().execute(tool, json.dumps(args), world=world)
    snapshot = score_world(
        world=dump_world(world), initial_state=data.initial_state, assertions=data.assertions
    )
    result = outcomes.evaluate(name, data.initial_state, data.assertions, snapshot)
    effects = outcomes.load_manifest(name).effects
    assert result.required == len(effects) == 2
    assert result.achieved == tuple(e.id for i, e in enumerate(effects) if i != missing)
    assert not result.blocked
    assert result.credit == (1.0 if missing is None else 0.5)
    assert result.complete == (missing is None)
    assert snapshot.task_completed_correctly == float(missing is None)
