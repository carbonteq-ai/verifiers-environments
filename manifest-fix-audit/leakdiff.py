"""Compare teacher contexts generated with old vs new manifests (leakctx.py outputs): values quoted by the teacher
that never appear in what the attempt saw (prompt, tool results, its own visible output/arguments), as in the
envaudit leak check. Reports leaks present only under the new manifests. Usage: leakdiff.py old.jsonl new.jsonl"""
import gzip, json, re, sys, glob
Q = "/home/hammad/projects/rl/.posttrain/state/automationbench-muted-grpo/local/qualitative/"
setdir = {"heldout": "heldout-ablation-3-s1/native-eval", "ab2": "ablation-2", "ab5": "ablation-5"}
QUOTE = re.compile(r'"([^"\n]{2,120})"|([\w.+-]+@[\w-]+(?:\.[\w-]+)+)|(?<![\w.])(\d[\d,.]*\d)(?![\w])')
def load(p): return {(r["set"], r["eid"]): r for r in map(json.loads, open(p))}
old, new = load(sys.argv[1]), load(sys.argv[2])
texts = {}
for s in {k[0] for k in new}:
    d = Q + (setdir.get(s) or f"ablation-3-all/round-{s[1:]}")
    for line in gzip.open(d + "/episodes.jsonl.gz", "rt"):
        rec = json.loads(line); t = rec["traces"][0]
        if (s, rec["id"]) not in new: continue
        pieces = []
        for n in t["nodes"]:
            m = n.get("message") or {}
            if m.get("role") in ("system", "user", "tool"): pieces.append(str(m.get("content")))
            elif m.get("role") == "assistant": pieces.append(str(m.get("content") or "") + json.dumps(m.get("tool_calls") or []))
        texts[(s, rec["id"])] = "\n".join(pieces).lower()
def leaks(r, seen):
    ctx = r.get("ctx") or {}; out = set()
    parts = [(ctx.get("first_message") or "")[len(r.get("task_text") or ""):]] + list((ctx.get("notes") or {}).values()) + list((ctx.get("receipt_notes") or {}).values())
    for text in parts:
        text = (text or "").replace('\\"', '"')
        for m in QUOTE.findall(text):
            for v in m:
                v = v.strip("\\ ").rstrip(".,")
                if len(v) < 3 or (re.fullmatch(r"[\d,.]+", v) and len(v) < 3): continue
                if v.lower() not in seen: out.add(v)
    return out
tot_old = tot_new = only_new = 0; errs = 0; examples = []
for k, n in new.items():
    if "error" in n or "error" in old.get(k, {}): errs += 1; continue
    seen = texts.get(k, "")
    lo, ln = leaks(old.get(k, {}), seen), leaks(n, seen)
    tot_old += bool(lo); tot_new += bool(ln)
    extra = ln - lo
    if extra: only_new += 1; examples.append((k, n["task"], sorted(extra)[:6]))
print(f"attempts {len(new)}; errors {errs}; with raw unseen quoted values: old {tot_old}, new {tot_new}; attempts with values only under new: {only_new}")
for e in examples[:40]: print(e)
