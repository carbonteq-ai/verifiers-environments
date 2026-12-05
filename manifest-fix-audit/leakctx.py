"""Teacher contexts (triggered profile, as ablation_driver.candidate / envaudit engine_audit.py) for failed attempts of
the given tasks. MODE=new re-runs the manifest assessments with the mounted environment and injects them into the
record first; MODE=old uses the recorded batches. Usage: leakctx.py out.jsonl catalog.json tasks-comma name=dir ..."""
import asyncio, gzip, json, os, sys, traceback
from hashlib import sha256
from pathlib import Path
import verifiers.v1 as vf
from automationbench_v1.tools import AutomationBenchState
from sdpo_ab_world import load_task
from abce.record.episode import Episode
from abce.record import build_record
from abce.teacher.build import TAIL, teacher_context
from abce.teacher.checklist import TeacherChecklist, recorded_outcomes
from abce.teacher.completion_feedback import with_completion_feedback
from abce.teacher.distillation_receipts import with_receipt_components
from abce.teacher.shadow_catalog import ShadowCatalog

mode = os.environ.get("MODE", "new")
out = open(sys.argv[1], "w"); cpath = Path(sys.argv[2]); tasks = set(sys.argv[3].split(","))
catalog = ShadowCatalog(cpath, sha256(cpath.read_bytes()).hexdigest())
profile = json.loads(Path("/r/payload/receipt-profile-triggered.json").read_text())
loaded = {}
async def rescore(record, task):
    ep = vf.WireEpisode.model_validate(record); tr = ep.traces[0]
    tr.state = AutomationBenchState(world=tr.info["automationbench"]["end_state"], initial_state=task.data.initial_state,
                                    assertions=task.data.assertions, artifacts={})
    tr.assessment_batches = []; tr.credit_assignments = []; tr.assessment_errors = []; tr.credit_errors = []
    await task.score_assessments(tr)
    return [b.model_dump(mode="json") for b in tr.assessment_batches]
for spec in sys.argv[4:]:
    name, d = spec.split("=", 1); d = Path(d)
    chains = {c["episode_id"]: c for c in (json.loads(l) for l in gzip.open(d / "chains.jsonl.gz", "rt"))}
    outcomes = {o["episode_id"]: o for o in json.loads((d / "outcomes.json").read_text())}
    for line in gzip.open(d / "episodes.jsonl.gz", "rt"):
        record = json.loads(line); eid = record["id"]
        tname = record["traces"][0]["task"]["data"]["name"]
        outcome = outcomes.get(eid, {})
        if tname not in tasks or outcome.get("success") == 1: continue
        row = {"set": name, "eid": eid, "task": tname}
        try:
            if mode == "new":
                if tname not in loaded: loaded[tname] = load_task(tname)
                record["traces"][0]["assessment_batches"] = asyncio.run(rescore(record, loaded[tname]))
            chain = chains.get(eid); ep = Episode(record)
            contract, reason = catalog.resolve(ep.task, chain)
            rec = build_record(ep, probe=True, manifest=True); checks = recorded_outcomes(rec)
            res = teacher_context(record, [record], chain, outcome, design="manifest", compact_action_notes=True, shadow_catalog=catalog)
            if res.context is not None:
                if checks: res = res.with_checklist(TeacherChecklist(checks, TAIL))
                res, _ = with_receipt_components(res, ep, chain, contract, profile["components"])
                res, _ = with_completion_feedback(res, contract, ep, chain, tuple(profile["completion_techniques"]))
            ctx = res.context or {}
            row["ctx"] = {"first_message": ctx.get("first_message"), "notes": ctx.get("notes"), "receipt_notes": ctx.get("receipt_notes")}
            row["task_text"] = next((m["content"] for m in chain["messages0"] if m["role"] == "user"), None) if chain else None
            row["manifest_items"] = [[i.check_id, i.outcome, i.polarity] for i in rec.items if i.origin == "manifest"]
        except Exception as ex:
            row["error"] = f"{type(ex).__name__}: {ex}"[:600]; row["tb"] = traceback.format_exc()[-1500:]
        out.write(json.dumps(row, default=str) + "\n"); out.flush(); print(name, tname, row.get("error", "")[:150], flush=True)
