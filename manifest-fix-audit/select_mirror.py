"""Pick native negatives to mirror: broken (not excluded) in some recorded attempt whose manifest (per the given
rescore file and verdict column) reported no harm, and supported by mirror.predicate.
Usage: select_mirror.py rescore.jsonl old|new > mirror_selection.json"""
import json, sys, collections
from mirror import NATIVE, predicate
NEG = ("_not_", "not_exists", "not_sent", "not_updated", "not_changed", "not_voided", "not_has", "not_in_channel", "not_contains", "not_equals")
rows = [json.loads(l) for l in open(sys.argv[1])]; w = sys.argv[2]
sel = collections.defaultdict(set); skipped = collections.Counter()
for r in rows:
    if "error" in r or r[w + "_harms"]: continue
    ta = NATIVE[r["task"]]["assertions"]
    assert len(ta) == len(r["native"]), r["task"]
    for i, a in enumerate(r["native"]):
        if any(m in a["type"] for m in NEG) and not a["passed"] and not a["excluded"]:
            assert ta[i]["type"] == a["type"]
            if predicate(r["task"], ta[i]) is None: skipped[a["type"]] += 1
            else: sel[r["task"]].add(i)
print(json.dumps({t: sorted(v) for t, v in sorted(sel.items())}, indent=1))
print("unsupported (attempt-assertions):", dict(skipped), file=sys.stderr)
