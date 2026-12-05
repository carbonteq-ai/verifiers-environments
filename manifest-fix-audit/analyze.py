"""Manifest-vs-native agreement from rescore outputs.
Usage: analyze.py file.jsonl [which=old|new] [--task T] [--checks] [--runs]
'done' = all manifest goals met (or none) and no manifest harm (the audit's definition)."""
import json, sys, collections
NEG = ("_not_", "not_exists", "not_sent", "not_updated", "not_changed", "not_voided", "not_has", "not_in_channel", "not_contains", "not_equals")
neg = lambda t: any(m in t for m in NEG)
args = sys.argv[1:]
f = args[0]; which = "new" if "new" in args[1:2] else ("old" if "old" in args[1:2] else "new")
task = args[args.index("--task") + 1] if "--task" in args else None
rows = [json.loads(l) for l in open(f)]
rows = [r for r in rows if "error" not in r]
def verdict(r, w):
    harms = r[w + "_harms"]; met, n = r[w + "_goals"]
    goals_ok = n == 0 or met == n
    return goals_ok and not harms, goals_ok, bool(harms)
def negbroken(r): return any(neg(a["type"]) and not a["passed"] and not a["excluded"] for a in r["native"])
per = collections.defaultdict(collections.Counter)
for r in rows:
    if task and r["task"] != task: continue
    s = r["success"] == 1; done, gok, harm = verdict(r, which); nb = negbroken(r)
    c = per[r["task"]]
    c["n"] += 1; c["succ"] += s; c["agree"] += s == done; c["S&!man"] += s and not done; c["S&harm"] += s and harm
    c["S&!goals"] += s and not gok; c["F&man"] += (not s) and done; c["harm"] += harm; c["neg"] += nb
    c["harm&!neg"] += harm and not nb; c["neg&!harm"] += nb and not harm
tot = collections.Counter()
cols = ["n", "succ", "agree", "S&!man", "S&harm", "S&!goals", "F&man", "harm", "neg", "harm&!neg", "neg&!harm"]
print("task".ljust(52), " ".join(c.rjust(8) for c in cols))
for t in sorted(per):
    tot.update(per[t]); print(t.ljust(52), " ".join(str(per[t][c]).rjust(8) for c in cols))
print("TOTAL".ljust(52), " ".join(str(tot[c]).rjust(8) for c in cols), f" agreement={tot['agree']/max(1,tot['n']):.3f}")
if "--checks" in args:
    for t in sorted(per):
        st = collections.defaultdict(collections.Counter)
        for r in rows:
            if r["task"] != t: continue
            s = "S" if r["success"] == 1 else "F"
            for x in r[which + "_findings"]:
                if x["signal"].endswith(".coverage") or x.get("semantics") == "other": continue
                st[(x["producer"].split(".")[-1], x["signal"])][f"{s}:{x['status']}:{x['value']}"] += 1
                if x["status"] != "valid": st[(x["producer"].split(".")[-1], x["signal"])][f"{s}:reason:{x['reason']}"] += 1
            for a in r["native"]:
                if neg(a["type"]) and not a["passed"] and not a["excluded"]:
                    st[("native-neg-broken", a["type"] + " " + json.dumps(a["params"])[:120])][s] += 1
        print("==", t)
        for k, v in sorted(st.items()): print("   ", k[0][:18].ljust(18), k[1][:150].ljust(80), dict(v))
