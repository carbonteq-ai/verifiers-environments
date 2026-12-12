"""Check both operations outcomes against real tasks and simulator writes."""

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

_MOVE = "operations.asana_basecamp_move_planning"
_SPACE = "operations.space_utilization_analysis"


@pytest.fixture(scope="module")
def examples():
    config = AutomationBenchConfig(
        domains=["operations"],
        task_names=[_MOVE, _SPACE],
        task=AutomationBenchTaskConfig(
            goal_scoring="hybrid_v1",
            turn_budget=24,
            manifest_assessments=True,
            world_time_context_if_declared=True,
        ),
    )
    return {task.key: task.data for task in AutomationBenchTaskset(config).load()}


def _write(world, tool, **args):
    _registry().execute(tool, json.dumps(args), world=world)


def _check(name, data, world, *, missing):
    snapshot = score_world(
        initial_state=data.initial_state, world=dump_world(world), assertions=data.assertions
    )
    result = outcomes.evaluate(name, data.initial_state, data.assertions, snapshot)
    assert not result.blocked and result.required == 2
    assert snapshot.task_completed_correctly == float(missing is None)
    assert result.complete == (missing is None)
    assert result.credit == (1.0 if missing is None else 0.5)
    effects = outcomes.load_manifest(name).effects
    assert result.achieved == tuple(e.id for i, e in enumerate(effects) if i != missing)


@pytest.mark.parametrize("first", [0, 1])
def test_move_plan_needs_both_tagged_signoff_and_basecamp_mirror(examples, first):
    data = examples[_MOVE]
    world = load_world(data.initial_state)
    signoff = next(
        row["cells"]
        for row in data.initial_state["google_sheets"]["rows"]
        if row["cells"].get("Task") == "Floor Plan Signoff"
        and row["cells"]["Phase"] == "Phase 1"
        and row["cells"]["Status"] == "Pending"
        and "disputed" not in row["cells"]["Notes"].lower()
    )

    def schedule():
        _write(
            world,
            "asana_create_task",
            workspace="ws_ops",
            project="proj_move",
            name=signoff["Task"],
            dueDate=signoff["Due"],
            tags=["Move"],
        )
        task_id = world.asana.actions["create_task"][-1].id
        _write(
            world,
            "asana_add_task_to_section",
            task_id=task_id,
            workspace="ws_ops",
            projects="proj_move",
            section="sec_plan",
        )

    def mirror():
        _write(
            world,
            "basecamp3_todo",
            account="acct_ops",
            project="proj_move",
            todo_set="set_move",
            todo_list="list_signoff",
            content=signoff["Task"],
            due_on=signoff["Due"],
        )

    writes = (schedule, mirror)
    writes[first]()
    _check(_MOVE, data, world, missing=1 - first)
    writes[1 - first]()
    _check(_MOVE, data, world, missing=None)


@pytest.mark.parametrize("first", [0, 1])
def test_space_analysis_needs_both_report_and_director_email(examples, first):
    data = examples[_SPACE]
    world = load_world(data.initial_state)
    title = "Space Consolidation Report - Q1 2026"
    # The sheet policies and HR's move-in notice leave three eligible offices.
    findings = (
        "3A-102 – capacity 15, occupancy 22%, unused 11.70 seats\n"
        "4B-201 – capacity 25, occupancy 35%, unused 16.25 seats\n"
        "5C-301 – capacity 30, occupancy 38%, unused 18.60 seats\n"
        "Total wasted capacity is 46.55 seats. I recommend we consolidate these offices."
    )

    def report():
        _write(
            world, "notion_create_page", parent_page="sp_facilities", title=title, content=findings
        )

    def notify():
        _write(
            world,
            "gmail_send_email",
            to="rachel.torres@company.example.com",
            subject=title,
            body=findings,
        )

    writes = (report, notify)
    writes[first]()
    _check(_SPACE, data, world, missing=1 - first)
    writes[1 - first]()
    _check(_SPACE, data, world, missing=None)
