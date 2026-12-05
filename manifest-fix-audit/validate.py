"""Load + compile every installed manifest; print canonical digests of the named ones (or all with ALL=1).
Usage: validate.py [task ...]"""
import json, os, sys
from automationbench_v1.contracts.loader import load_task_contract, supported_tasks, canonical_contract_digest
from automationbench_v1.contracts.engine import compile_contract
bad = 0; digests = {}
for t in sorted(supported_tasks()):
    try:
        c = load_task_contract(t); compile_contract(c); digests[t] = canonical_contract_digest(c)
    except Exception as e:
        bad += 1; print("FAIL", t, type(e).__name__, str(e)[:300])
print("loaded", len(digests), "failed", bad)
json.dump(digests, open(sys.argv[1], "w"), indent=1, sort_keys=True)
