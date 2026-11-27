"""Durable ownership for one pinned feedback-authoring batch."""

import json
import re
import sqlite3
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from ..capture import canonical_json
from .feedback_authoring import FeedbackAuthoringItem, build_feedback_authoring_batches

_CONTENT_DIGEST = re.compile(r"[0-9a-f]{64}")
_ACTION_BINDINGS = (
    "schema_version",
    "task",
    "split",
    "packet_sha256",
    "draft_sha256",
    "review_sha256",
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS wave (id INTEGER PRIMARY KEY CHECK (id = 1), identity TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tasks (
    ordinal INTEGER NOT NULL UNIQUE, task TEXT PRIMARY KEY, packet TEXT NOT NULL,
    deferred_reason TEXT
);
CREATE TABLE IF NOT EXISTS attempts (
    claim TEXT PRIMARY KEY, task TEXT NOT NULL REFERENCES tasks(task), worker TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('active', 'released', 'recorded')),
    evidence TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS one_task_owner ON attempts(task) WHERE state != 'released';
CREATE UNIQUE INDEX IF NOT EXISTS one_active_assignment ON attempts(worker) WHERE state = 'active';
"""


@dataclass(frozen=True)
class Assignment:
    claim: str
    task: str
    worker: str
    packet: dict


@contextmanager
def transaction(path: Path):
    connection = sqlite3.connect(path, timeout=30, isolation_level=None)
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize(path: Path, inventory: dict, batch_number: int) -> None:
    inventory_batches = inventory["batches"]
    rebuilt = build_feedback_authoring_batches(
        [task for batch in inventory_batches for task in batch["tasks"]]
    )
    if canonical_json(inventory_batches) != canonical_json(rebuilt):
        raise ValueError("inventory differs from its canonical ten-task batches")
    batches = [batch for batch in inventory_batches if batch["batch"] == batch_number]
    if len(batches) != 1:
        raise ValueError("expected exactly one inventory batch with this number")
    batch = batches[0]
    if batch.get("schema_version") != 1 or batch.get("stage") != "proposal":
        raise ValueError("unsupported feedback inventory batch")
    items = [FeedbackAuthoringItem.model_validate(task) for task in batch["tasks"]]
    if not 1 <= len(items) <= 10 or len({item.task for item in items}) != len(items):
        raise ValueError("wave needs one to ten distinct task packets")
    identity = sha256(canonical_json(batch).encode()).hexdigest()
    with transaction(path) as db:
        for statement in SCHEMA.strip().split(";"):
            if statement.strip():
                db.execute(statement)
        prior = db.execute("SELECT identity FROM wave WHERE id = 1").fetchone()
        if prior:
            if prior["identity"] != identity:
                raise ValueError("this database already belongs to a different batch")
            db.execute(
                "UPDATE tasks SET deferred_reason = NULL WHERE deferred_reason = ?",
                ("no_installed_scoring_manifest",),
            )
            return
        db.execute("INSERT INTO wave VALUES (1, ?)", (identity,))
        db.executemany(
            "INSERT INTO tasks VALUES (?, ?, ?, ?)",
            [
                (
                    index,
                    item.task,
                    canonical_json(item.model_dump(mode="json")),
                    None,
                )
                for index, item in enumerate(items, start=1)
            ],
        )


def claim(path: Path, worker: str, task: str | None = None) -> Assignment | None:
    if not worker.strip() or len(worker) > 120:
        raise ValueError("worker identity must be nonempty and bounded")
    with transaction(path) as db:
        existing = db.execute(
            """SELECT a.claim, a.task, t.packet FROM attempts a JOIN tasks t USING (task)
            WHERE a.worker = ? AND a.state = 'active'""",
            (worker,),
        ).fetchone()
        if existing:
            if task and task != existing["task"]:
                raise ValueError("worker already owns another active task")
            return Assignment(
                existing["claim"], existing["task"], worker, json.loads(existing["packet"])
            )
        item = db.execute(
            """SELECT t.task, t.packet FROM tasks t WHERE t.deferred_reason IS NULL
            AND (? IS NULL OR t.task = ?)
            AND NOT EXISTS (SELECT 1 FROM attempts a WHERE a.task = t.task AND a.state != 'released')
            ORDER BY t.ordinal LIMIT 1""",
            (task, task),
        ).fetchone()
        if item is None:
            return None
        token = uuid4().hex
        db.execute(
            "INSERT INTO attempts VALUES (?, ?, ?, 'active', NULL)", (token, item["task"], worker)
        )
        return Assignment(token, item["task"], worker, json.loads(item["packet"]))


def _finish(
    path: Path,
    worker: str,
    token: str,
    state: str,
    evidence: dict,
    publish: Callable[[], None] | None = None,
) -> None:
    rendered = canonical_json(evidence)
    with transaction(path) as db:
        owner = db.execute(
            """SELECT a.task, a.worker, a.state, a.evidence, t.packet
            FROM attempts a JOIN tasks t USING (task) WHERE a.claim = ?""",
            (token,),
        ).fetchone()
        if not owner or owner["worker"] != worker:
            raise ValueError("claim does not belong to this worker")
        if evidence["task"] != owner["task"]:
            raise ValueError("evidence task does not match the claim")
        packet = json.loads(owner["packet"])
        if "split" in evidence and evidence["split"] != packet["split"]:
            raise ValueError("evidence split does not match the claimed inventory")
        qualification = evidence.get("qualification")
        unscored = packet["scoring_manifest_sha256"] is None
        if state == "recorded" and (
            qualification not in ((None, "public_unscored") if unscored else (None,))
            or (
                unscored
                and evidence.get("status") == "public_controls_passed"
                and qualification != "public_unscored"
            )
        ):
            raise ValueError(
                "evidence qualification does not match the claimed scoring availability"
            )
        binds_packet = evidence.get("status") == "public_controls_passed" or (
            "packet_sha256" in evidence or evidence.get("native_effects") is not None
        )
        if (
            binds_packet
            and evidence.get("packet_sha256") != sha256(owner["packet"].encode()).hexdigest()
        ):
            raise ValueError("evidence packet does not match the claimed inventory")
        if owner["state"] == state and owner["evidence"] == rendered:
            return
        if owner["state"] != "active":
            raise ValueError("claim is no longer active")
        if publish is not None:
            publish()
        db.execute(
            "UPDATE attempts SET state = ?, evidence = ? WHERE claim = ?", (state, rendered, token)
        )


def _case_names(value: object) -> set[str]:
    if not isinstance(value, list) or not all(
        isinstance(name, str) and name.strip() for name in value
    ):
        return set()
    names = set(value)
    return names if len(names) == len(value) else set()


def _validate_action_controls(evidence: dict) -> None:
    actions = evidence["action_controls"]
    if (
        not isinstance(actions, dict)
        or actions.get("schema_version") != 1
        or actions.get("scope") != "synthetic_action_controls_only"
        or actions.get("status") != "public_action_controls_passed"
        or any(actions.get(key) != evidence.get(key) for key in _ACTION_BINDINGS)
        or not isinstance(digest := actions.get("controls_sha256"), str)
        or not _CONTENT_DIGEST.fullmatch(digest)
    ):
        raise ValueError("action control receipt must pass and match the composite receipt")

    case_kinds: dict[str, str] = {}
    completion_tools: dict[str, str] = {}
    acknowledged_completions: dict[str, set[str]] = {}
    cases = actions.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("action control receipt needs passing cases")
    for case in cases:
        if (
            not isinstance(case, dict)
            or not isinstance(name := case.get("name"), str)
            or not name.strip()
            or name in case_kinds
            or case.get("passed") is not True
            or not isinstance(case.get("expected"), dict)
            or case.get("observed") != case["expected"]
            or not isinstance(next_action := case.get("next_action"), dict)
            or (kind := next_action.get("kind"))
            not in ("action", "read", "defer", "unmapped", "inspect_write", "complete_write")
            or kind != case.get("expected_next_kind")
        ):
            raise ValueError("action control receipt needs distinct passing cases")
        case_kinds[name] = kind
        expected = case.get("expected_completions")
        if expected is not None or "observed_completions" in case:
            if not isinstance(expected, dict) or case.get("observed_completions") != expected:
                raise ValueError("action control receipt needs matching completion outcomes")
            acknowledged_completions[name] = {
                tool for tool, status in expected.items() if status == "acknowledged"
            }
        if kind == "complete_write":
            tool = next_action.get("tool")
            if (
                not isinstance(tool, str)
                or not tool.strip()
                or not isinstance(next_action.get("known_arguments"), dict)
                or expected is None
                or expected.get(tool) != "missing"
            ):
                raise ValueError("action control receipt needs a verified missing completion")
            completion_tools[name] = tool
    positive = _case_names(actions.get("positive_cases"))
    contrast = _case_names(actions.get("contrast_cases"))
    if (
        not positive
        or not contrast
        or len(positive | contrast) < 2
        or not contrast <= case_kinds.keys()
        or any(case_kinds.get(name) not in {"action", "complete_write"} for name in positive)
        or any(
            not any(
                tool in acknowledged_completions.get(case, ()) for case in contrast if case != name
            )
            for name, tool in completion_tools.items()
        )
    ):
        raise ValueError(
            "action control receipt needs distinct passing positive and contrast cases"
        )


def record(
    path: Path,
    worker: str,
    token: str,
    evidence: dict,
    *,
    publish: Callable[[], None] | None = None,
) -> None:
    """Optionally publish the reviewed files while the active claim is locked."""
    if evidence.get("status") == "public_controls_passed":
        digest_keys = ["packet_sha256", "draft_sha256", "controls_sha256", "review_sha256"]
        if evidence.get("schema_version") != 1 or not all(
            isinstance(value := evidence.get(key), str) and _CONTENT_DIGEST.fullmatch(value)
            for key in digest_keys
        ):
            raise ValueError("public control receipt needs all content digests")
        has_action_controls = "action_controls" in evidence
        cases = evidence.get("cases")
        if (
            not isinstance(cases, list)
            or not (cases or has_action_controls)
            or not all(isinstance(case, dict) and case.get("passed") is True for case in cases)
        ):
            raise ValueError("public control receipt needs passing cases")
        if has_action_controls:
            _validate_action_controls(evidence)
    elif evidence.get("status") == "deferred" and str(evidence.get("reason", "")).strip():
        if "action_controls" in evidence:
            raise ValueError("action control receipt requires a passing composite receipt")
    else:
        raise ValueError("record needs a public control receipt or explicit defer")
    if (native := evidence.get("native_effects")) is not None and (
        not isinstance(native, dict)
        or native.get("schema_version") != 1
        or native.get("scope") != "public_synthetic_native_effects"
        or native.get("task") != evidence["task"]
        or native.get("packet_sha256") != evidence.get("packet_sha256")
        or native.get("status") != "passed"
        or not isinstance(suite_digest := native.get("effect_suite_sha256"), str)
        or not _CONTENT_DIGEST.fullmatch(suite_digest)
        or not native.get("cases")
        or not all(
            isinstance(case, dict) and case.get("passed") is True for case in native["cases"]
        )
    ):
        raise ValueError("native effect receipt must pass and match the public packet")
    _finish(path, worker, token, "recorded", evidence, publish)


def release(path: Path, worker: str, token: str, task: str, reason: str) -> None:
    if not reason.strip():
        raise ValueError("release requires a reason")
    _finish(path, worker, token, "released", {"task": task, "reason": reason})


def active_assignments(path: Path) -> list[Assignment]:
    """Read the current public packets without creating or transferring claims."""
    with transaction(path) as db:
        rows = db.execute(
            """SELECT a.claim, a.task, a.worker, t.packet
            FROM attempts a JOIN tasks t USING (task)
            WHERE a.state = 'active' ORDER BY t.ordinal"""
        ).fetchall()
    return [
        Assignment(row["claim"], row["task"], row["worker"], json.loads(row["packet"]))
        for row in rows
    ]


def status(path: Path) -> list[dict]:
    with transaction(path) as db:
        tasks = db.execute("SELECT * FROM tasks ORDER BY ordinal").fetchall()
        attempts = db.execute("SELECT * FROM attempts ORDER BY rowid").fetchall()
    by_task = {row["task"]: [] for row in tasks}
    for row in attempts:
        attempt = {key: row[key] for key in ("claim", "worker", "state")}
        if row["evidence"]:
            attempt["evidence"] = json.loads(row["evidence"])
        by_task[row["task"]].append(attempt)
    return [
        {
            "task": row["task"],
            "deferred_reason": row["deferred_reason"],
            "attempts": by_task[row["task"]],
        }
        for row in tasks
    ]
