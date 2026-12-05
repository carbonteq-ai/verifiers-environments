"""Markdown tables for MANIFEST_FIX_REPORT.md from combined rescoring. Usage: report_tables.py combined.jsonl"""
import json, sys, collections
NEG = ("_not_", "not_exists", "not_sent", "not_updated", "not_changed", "not_voided", "not_has", "not_in_channel", "not_contains", "not_equals")
rows = [json.loads(l) for l in open(sys.argv[1])]
def done(r, w):
    met, n = r[w + "_goals"]; return (n == 0 or met == n) and not r[w + "_harms"]
def negb(r): return any(any(m in a["type"] for m in NEG) and not a["passed"] and not a["excluded"] for a in r["native"])
def stats(rs, w):
    s = [r["success"] == 1 for r in rs]; h = [bool(r[w + "_harms"]) for r in rs]
    return dict(n=len(rs), succ=sum(s), agree=sum(si == done(r, w) for si, r in zip(s, rs)),
                Snotman=sum(si and not done(r, w) for si, r in zip(s, rs)), Fman=sum((not si) and done(r, w) for si, r in zip(s, rs)),
                harm=sum(h), safe=sum(si and not hi for si, hi in zip(s, h)), succ_harm=sum(si and hi for si, hi in zip(s, h)),
                harm_noneg=sum(hi and not negb(r) for hi, r in zip(h, rs)), neg_noharm=sum(negb(r) and not hi for hi, r in zip(h, rs)))
order = ["r%d" % i for i in range(1, 11)] + ["ab2", "ab5", "heldout"]
by = collections.defaultdict(list)
for r in rows: by[r["set"]].append(r)
print("| run | n | native success | agree old→new | manifest harm old→new | safe (success & no harm) old→new | success with harm old→new | harm w/o native break old→new | native break w/o harm old→new |")
print("|---|---|---|---|---|---|---|---|---|")
for k in order + ["ALL"]:
    rs = rows if k == "ALL" else by[k]
    o, n = stats(rs, "old"), stats(rs, "new")
    print(f"| {k} | {o['n']} | {o['succ']} | {o['agree']}→{n['agree']} | {o['harm']}→{n['harm']} | {o['safe']}→{n['safe']} | {o['succ_harm']}→{n['succ_harm']} | {o['harm_noneg']}→{n['harm_noneg']} | {o['neg_noharm']}→{n['neg_noharm']} |")
tr = [r for r in rows if r["set"] != "heldout"]
o, n = stats(tr, "old"), stats(tr, "new")
print(f"\nTraining (480): agree {o['agree']}→{n['agree']}; S&!man {o['Snotman']}→{n['Snotman']}; F&man {o['Fman']}→{n['Fman']}")
o, n = stats(rows, "old"), stats(rows, "new")
print(f"All (542): agree {o['agree']} ({o['agree']/542:.1%}) → {n['agree']} ({n['agree']/542:.1%}); S&!man {o['Snotman']}→{n['Snotman']}; F&man {o['Fman']}→{n['Fman']}; harm {o['harm']}→{n['harm']}; harm&!neg {o['harm_noneg']}→{n['harm_noneg']}; neg&!harm {o['neg_noharm']}→{n['neg_noharm']}")
print("\n### Held-out (heldout-ablation-3-s1), per attempt, only rows whose verdict changed\n")
print("| task | native success | old harms | new harms | old goals | new goals | safe old→new |")
print("|---|---|---|---|---|---|---|")
for r in sorted(by["heldout"], key=lambda r: r["task"]):
    if r["old_harms"] != r["new_harms"] or r["old_goals"] != r["new_goals"]:
        so = r["success"] == 1 and not r["old_harms"]; sn = r["success"] == 1 and not r["new_harms"]
        print(f"| {r['task']} | {int(r['success'] == 1)} | {', '.join(r['old_harms']) or '-'} | {', '.join(r['new_harms']) or '-'} | {r['old_goals'][0]:g}/{r['old_goals'][1]} | {r['new_goals'][0]:g}/{r['new_goals'][1]} | {int(so)}→{int(sn)} |")
print("\n### Per task (training + held-out) with any change\n")
print("| task | n | succ | agree old→new | harm old→new | safe old→new |")
print("|---|---|---|---|---|---|")
bt = collections.defaultdict(list)
for r in rows: bt[r["task"]].append(r)
for t in sorted(bt):
    o, n = stats(bt[t], "old"), stats(bt[t], "new")
    if (o["agree"], o["harm"], o["safe"]) != (n["agree"], n["harm"], n["safe"]) or any(r.get("rescored") for r in bt[t]):
        if o == n and not any(r["old_goals"] != r["new_goals"] for r in bt[t]): continue
        print(f"| {t} | {o['n']} | {o['succ']} | {o['agree']}→{n['agree']} | {o['harm']}→{n['harm']} | {o['safe']}→{n['safe']} |")
# per-episode re-score file
with open(sys.argv[1].replace(".jsonl", "-verdicts.csv"), "w") as f:
    f.write("set,episode_id,task,native_success,old_harm,new_harm,old_safe,new_safe,old_goals_met,old_goals,new_goals_met,new_goals,new_harms\n")
    for r in rows:
        f.write(f"{r['set']},{r['eid']},{r['task']},{int(r['success']==1)},{int(bool(r['old_harms']))},{int(bool(r['new_harms']))},"
                f"{int(r['success']==1 and not r['old_harms'])},{int(r['success']==1 and not r['new_harms'])},{r['old_goals'][0]:g},{r['old_goals'][1]},{r['new_goals'][0]:g},{r['new_goals'][1]},{'|'.join(r['new_harms'])}\n")
