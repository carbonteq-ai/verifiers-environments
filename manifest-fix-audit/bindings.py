"""For each task: each manifest binding's status, current canonical sha and value (truncated).
Usage: bindings.py task ...   Also: DUMP=1 prints the full public initial state keys/collections."""
import hashlib, json, os, sys
from automationbench_v1.contracts.loader import load_task_contract
from automationbench_v1.capture import canonical_json
from automationbench_v1.public_state import public_initial_state
from sdpo_ab_world import load_task
for name in sys.argv[1:]:
    task = load_task(name)
    src = {"task_evidence": {"task_name": name, "initial": public_initial_state(task.data.initial_state),
                             "prompt": task.data.model_dump(mode="json")["prompt"]}}
    c = load_task_contract(name)
    print("==", name)
    for b in c.bindings:
        v = src
        try:
            for p in b.path: v = v[p]
            sha = hashlib.sha256(canonical_json(v).encode()).hexdigest()
            print(" ", "OK " if sha == b.canonical_sha256 else "MISMATCH", list(b.path), sha, canonical_json(v)[:int(os.environ.get("W", "300"))])
        except Exception as e:
            print("  MISSING", list(b.path), repr(e))
    if os.environ.get("DUMP"):
        print(json.dumps(src["task_evidence"]["initial"], default=str)[:int(os.environ.get("DUMP"))])
