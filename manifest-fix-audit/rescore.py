"""Re-run the environment's manifest assessments on recorded attempts (CPU, offline).
Usage: rescore.py out.jsonl name=dir ...   (dir holds episodes.jsonl.gz + outcomes.json)
Env: RESCORE_ONLY=task1,task2 restricts tasks. Uses whatever automationbench_v1 is first on PYTHONPATH."""
import asyncio, gzip, json, os, sys, time, traceback
from pathlib import Path
import verifiers.v1 as vf
from automationbench_v1.tools import AutomationBenchState
from automationbench_v1.contracts.loader import supported_tasks
from sdpo_ab_world import load_task
from sdpo_ab_metrics import manifest_findings, manifest_harms, manifest_goals

only = set(filter(None, os.environ.get("RESCORE_ONLY", "").split(",")))
supported = set(supported_tasks())
out = open(sys.argv[1], "w")
tasks = {}

def flat(trace_dict):
    rec = {"traces": [trace_dict]}
    return [{k: x[k] for k in ("producer", "signal", "semantics", "check_id", "direction", "value", "status", "reason", "kind")}
            for x in manifest_findings(rec) if x["kind"] == "trace"]

async def rescore(record, task):
    ep = vf.WireEpisode.model_validate(record)
    trace = ep.traces[0]
    retained = trace.info.get("automationbench", {})
    data = task.data
    trace.state = AutomationBenchState(world=retained["end_state"], initial_state=data.initial_state,
                                       assertions=data.assertions, artifacts={})
    trace.assessment_batches = []; trace.credit_assignments = []; trace.assessment_errors = []; trace.credit_errors = []
    await task.score_assessments(trace)
    return trace.model_dump(mode="json"), list(trace.assessment_errors)

for spec in sys.argv[2:]:
    name, d = spec.split("=", 1); d = Path(d)
    outcomes = {o["episode_id"]: o for o in json.loads((d / "outcomes.json").read_text())}
    for line in gzip.open(d / "episodes.jsonl.gz", "rt"):
        record = json.loads(line)
        t = record["traces"][0]; tname = t["task"]["data"]["name"]
        if only and tname not in only: continue
        o = outcomes.get(record["id"]) or outcomes.get(t["episode_id"]) or {}
        old = flat(t)
        row = {"set": name, "eid": record["id"], "task": tname, "success": o.get("success"),
               "old_harms": manifest_harms(old), "old_goals": manifest_goals(old),
               "native": [{"type": a["type"], "passed": a["passed"], "excluded": a.get("excluded"), "params": a.get("params")}
                          for a in t["info"]["automationbench"].get("assertions", [])]}
        t0 = time.time()
        try:
            if tname not in supported:
                row["new_findings"] = []; row["unsupported"] = True
            else:
                if tname not in tasks: tasks[tname] = load_task(tname)
                nt, errs = asyncio.run(rescore(record, tasks[tname]))
                row["new_findings"] = flat(nt); row["errors"] = errs
            row["old_findings"] = old
            row["new_harms"] = manifest_harms(row["new_findings"]); row["new_goals"] = manifest_goals(row["new_findings"])
        except Exception as ex:
            row["error"] = f"{type(ex).__name__}: {ex}"[:800]; row["tb"] = traceback.format_exc()[-2000:]
        row["secs"] = round(time.time() - t0, 2)
        out.write(json.dumps(row, default=str) + "\n"); out.flush()
        print(name, tname, row.get("error", "")[:200], row["secs"], flush=True)
