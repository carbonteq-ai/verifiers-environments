from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from threading import Barrier

import pytest

from automationbench_v1.calibration.feedback_authoring import build_feedback_authoring_batches
from automationbench_v1.calibration.feedback_wave import claim, initialize, record, release, status
from automationbench_v1.capture import canonical_json


def inventory(count=10):
    rows = [
        {
            "task": f"simple.task{index:02}",
            "domain": "simple",
            "split": "reserved" if index == 0 else "unclassified",
            "request": "Process the named contact.",
            "tools": ["airtable_create_record"],
            "scoring_manifest_sha256": "a" * 64,
        }
        for index in range(count)
    ]
    return {"batches": build_feedback_authoring_batches(rows)}


def test_ten_concurrent_workers_receive_distinct_twice_readable_assignments(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(), 1)
    barrier = Barrier(10)

    def acquire(index):
        barrier.wait(timeout=10)
        return claim(path, f"worker-{index}")

    with ThreadPoolExecutor(max_workers=10) as pool:
        assignments = list(pool.map(acquire, range(10)))
    assert all(assignments)
    assert len({item.task for item in assignments}) == 10
    assert len({item.claim for item in assignments}) == 10
    assert claim(path, "overflow-worker") is None
    initialize(path, inventory(), 1)
    for item in assignments:
        assert claim(path, item.worker) == item
        assert set(item.packet) == {
            "task",
            "domain",
            "split",
            "request",
            "tools",
            "scoring_manifest_sha256",
        }


def test_released_claim_cannot_overwrite_reassigned_evidence(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    old = claim(path, "worker-a")
    release(path, old.worker, old.claim, old.task, "worker stopped")
    new = claim(path, "worker-b")
    assert new.task == old.task and new.claim != old.claim
    receipt = {
        "task": old.task,
        "schema_version": 1,
        "status": "public_controls_passed",
        "packet_sha256": sha256(canonical_json(new.packet).encode()).hexdigest(),
        "draft_sha256": "a" * 64,
        "controls_sha256": "b" * 64,
        "review_sha256": "c" * 64,
        "cases": [{"name": "first write", "passed": True}],
    }
    with pytest.raises(ValueError, match="no longer active"):
        record(path, old.worker, old.claim, receipt)
    with pytest.raises(ValueError, match="packet"):
        record(path, new.worker, new.claim, {**receipt, "packet_sha256": "d" * 64})
    native = {
        "schema_version": 1,
        "scope": "public_synthetic_native_effects",
        "task": receipt["task"],
        "packet_sha256": receipt["packet_sha256"],
        "effect_suite_sha256": "e" * 64,
        "status": "failed",
        "cases": [{"passed": False}],
    }
    with pytest.raises(ValueError, match="native effect receipt"):
        record(path, new.worker, new.claim, {**receipt, "native_effects": native})
    record(path, new.worker, new.claim, receipt)
    record(path, new.worker, new.claim, receipt)
    attempts = status(path)[0]["attempts"]
    assert [entry["state"] for entry in attempts] == ["released", "recorded"]
    assert attempts[1]["evidence"] == receipt


def test_refuses_mutated_inventory_and_a_different_valid_wave(tmp_path):
    path = tmp_path / "wave.sqlite"
    original = inventory(12)
    initialize(path, original, 1)
    with pytest.raises(ValueError, match="different batch"):
        initialize(path, original, 2)
    original["batches"][0]["tasks"][0]["request"] = "Changed request"
    with pytest.raises(ValueError, match="canonical"):
        initialize(path, original, 1)


def test_deferred_task_keeps_packet_bound_effect_evidence(tmp_path):
    path = tmp_path / "wave.sqlite"
    initialize(path, inventory(1), 1)
    assignment = claim(path, "author")
    digest = sha256(canonical_json(assignment.packet).encode()).hexdigest()
    effects = {
        "schema_version": 1,
        "scope": "public_synthetic_native_effects",
        "task": assignment.task,
        "packet_sha256": digest,
        "effect_suite_sha256": "d" * 64,
        "status": "passed",
        "cases": [{"passed": True}],
    }
    deferred = {
        "task": assignment.task,
        "status": "deferred",
        "reason": "no authoritative policy",
        "packet_sha256": digest,
        "native_effects": effects,
    }
    bad = {
        **deferred,
        "packet_sha256": "f" * 64,
        "native_effects": {**effects, "packet_sha256": "f" * 64},
    }
    with pytest.raises(ValueError, match="claimed inventory"):
        record(path, "author", assignment.claim, bad)
    record(path, "author", assignment.claim, deferred)
    assert status(path)[0]["attempts"][0]["evidence"] == deferred
