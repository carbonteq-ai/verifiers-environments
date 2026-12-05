"""combined.jsonl: every recorded attempt with old (recorded/baseline) and new verdicts.
Rows of tasks rescored with the new manifests come from the pass file; all other tasks' manifests are byte-identical
to HEAD, so their new verdict is the baseline rescore (which reproduces the recording 542/542).
Usage: merge.py baseline.jsonl pass.jsonl out.jsonl"""
import json, sys
base = [json.loads(l) for l in open(sys.argv[1])]
p = {(r["set"], r["eid"]): r for r in map(json.loads, open(sys.argv[2]))}
with open(sys.argv[3], "w") as out:
    for r in base:
        n = p.get((r["set"], r["eid"]))
        if n is not None:
            assert "error" not in n, (n["task"], n.get("error"))
            r = dict(r, new_findings=n["new_findings"], new_harms=n["new_harms"], new_goals=n["new_goals"], rescored=True)
        out.write(json.dumps(r) + "\n")
print("rows", len(base), "rescored", len(p))
