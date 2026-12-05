"""Rescore one recorded attempt and print every manifest assessment (all subject kinds) for the given signal substring.
Usage: debug_one.py /q/<set-dir> <episode_id> [signal-substr]"""
import asyncio, gzip, json, sys
import verifiers.v1 as vf
from automationbench_v1.tools import AutomationBenchState
from sdpo_ab_world import load_task
d, eid = sys.argv[1], sys.argv[2]; sub = sys.argv[3] if len(sys.argv) > 3 else ""
for line in gzip.open(d + "/episodes.jsonl.gz", "rt"):
    r = json.loads(line)
    if r["id"] != eid: continue
    ep = vf.WireEpisode.model_validate(r); tr = ep.traces[0]
    task = load_task(tr.task.data.name if hasattr(tr.task.data, "name") else r["traces"][0]["task"]["data"]["name"])
    tr.state = AutomationBenchState(world=tr.info["automationbench"]["end_state"], initial_state=task.data.initial_state, assertions=task.data.assertions, artifacts={})
    tr.assessment_batches = []; tr.credit_assignments = []; tr.assessment_errors = []
    asyncio.run(task.score_assessments(tr))
    print("errors", tr.assessment_errors)
    for b in tr.assessment_batches:
        for a in b.assessments or []:
            if sub in a.signal.signal_id:
                print(b.run.producer_id.split(".")[-1], a.subject.kind, a.signal.signal_id, a.status, a.value, a.reason)
        for ev in (getattr(b, "evidence", None) or [])[:0]: pass
    break
