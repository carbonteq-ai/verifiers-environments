"""Offline evidence and simulator helpers. No model outputs in source control."""

import asyncio
import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import pytest
import verifiers.v1 as vf

from automationbench_v1.capture import collect_local_evidence
from automationbench_v1.expansion import OUTPUTS, TASKS
from automationbench_v1.limited_tools import (
    AutomationBenchLimitedToolset,
    AutomationBenchLimitedToolsetConfig,
)
from automationbench_v1.outcomes import Outcomes, bind
from automationbench_v1.outcomes.v2 import evaluate_v2
from automationbench_v1.scoring import score_world
from automationbench_v1.taskset import (
    AutomationBenchConfig,
    AutomationBenchTaskConfig,
    AutomationBenchTaskset,
)
from automationbench_v1.tools import AutomationBenchState


def sample(name: str) -> dict[str, Any]:
    folder = os.environ.get("AB160_EVIDENCE")
    if not folder:
        pytest.skip("set AB160_EVIDENCE for private archive examples")
    data = json.loads((Path(folder) / f"{name}.json").read_bytes())
    assert data["task"] == name
    bind(name, tuple(data["checks"]), data["prompt"], data["initial"])
    return data


def verdict(data: dict[str, Any]) -> Outcomes:
    checks = tuple(data["checks"])
    snapshot = score_world(world=data["world"], initial_state=data["initial"], assertions=checks)
    return evaluate_v2(
        data["task"], data["initial"], checks, snapshot, pulled=frozenset(data.get("pulled", ()))
    )


@lru_cache(maxsize=1)
def expansion_tasks():
    config = AutomationBenchConfig(
        domains=["finance", "hr", "marketing", "operations", "sales", "support"],
        task_names=list(TASKS),
        task=AutomationBenchTaskConfig(
            toolset="limited_zapier",
            strict_tool_arguments=True,
            deterministic_world=True,
            manifest_assessments=True,
            capture_actions=True,
            goal_scoring="outcomes_v1",
            world_time_context=True,
        ),
    )
    return {t.key: t for t in AutomationBenchTaskset(config).load()}


def command(effect: str) -> tuple[str, dict[str, Any]]:
    kind, *p = effect.split("|")
    args: dict[str, Any]
    match kind:
        case "log":
            args = {
                "spreadsheet_id": "desk",
                "worksheet_id": "journal",
                "cells": {"Case": p[0], "Action": p[1]},
            }
        case "mail":
            args = {"to": p[0], "subject": p[1], "body": p[2]}
        case "post":
            args = {"channel": p[0], "text": p[1]}
        case "todo":
            args = {"workspace": "team", "name": p[0]}
        case "issue":
            args = {"project": "OPS", "issuetype": "Task", "summary": p[0]}
        case "crm":
            args = {"subject": p[0], "priority": "High"}
        case "sms":
            args = {"from_number": "+12025550100", "to_number": p[0], "message": p[1]}
        case _:
            raise ValueError(kind)
    return OUTPUTS[kind][0], args


def supplemental(name: str, effects) -> Outcomes:
    task = expansion_tasks()[name]
    trace: Any = vf.Trace(
        agent=vf.AgentInfo(config=vf.AgentConfig()),
        task=vf.TraceTask(type=type(task).__name__, data=task.data),
        state=AutomationBenchState(),
    )
    # Local task setup discards its runtime before touching the simulator.
    from unittest.mock import Mock

    asyncio.run(task.setup(trace, Mock(spec=vf.Runtime)))
    tools = AutomationBenchLimitedToolset(
        AutomationBenchLimitedToolsetConfig(allowed_tools=task.data.zapier_tools)
    )
    tools._inert_state = trace.state
    with collect_local_evidence() as records:
        for e in effects:
            fn, args = command(e)
            tools.invoke(fn, **args)
            action = records[-1]["action"]
            assert action["before_digest"] != action["after_digest"]
    return evaluate_v2(name, task.data.initial_state, task.data.assertions, task._snapshot(trace))
