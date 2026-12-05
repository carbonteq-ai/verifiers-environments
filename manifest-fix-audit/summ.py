"""One line per manifest check. Usage: summ.py <task-file-stem-or-path>"""
import json, sys, os
D = "/home/hammad/projects/abenv-manifest-wt/environments/automationbench_v1/src/automationbench_v1/contracts/tasks/"
f = sys.argv[1] if sys.argv[1].endswith(".json") else D + sys.argv[1] + ".json"
c = json.load(open(f))
def v(x):
    if x is None: return None
    if x.get("kind") == "field": return ".".join(map(str, x["path"]))
    if x.get("kind") == "text": return "text(" + "+".join(p if isinstance(p, str) else v(p) for p in x["parts"]) + ")"
    return repr(x.get("value")) if "value" in x else json.dumps(x)[:120]
def summ(p):
    if p is None: return "-"
    op = p.get("op")
    if op in ("all", "any"): return op + "(" + ", ".join(summ(a) for a in p["args"]) + ")"
    if op == "not": return "not " + summ(p["arg"])
    if op == "mentions": return f"mentions({v(p['text'])},{v(p.get('value'))},{p.get('mode')})"
    if op in ("eq", "ne", "lt", "lte", "gt", "gte", "in"): return f"{op}({v(p.get('left'))},{v(p.get('right'))})"
    return json.dumps(p)[:300]
for k, s in c["sources"].items(): print("src", k, json.dumps(s)[:220])
for ch in c["checks"]:
    print("*", ch["check_id"], ch.get("signal_id"), ch.get("role"), ch["operator"], "pop=" + str(ch.get("population")), "src=" + str(ch.get("source")), ch.get("semantics", ""), ch.get("match_cardinality", ""))
    for key in ("required_when", "prohibited_when", "effect_match", "where", "predicate"):
        if key in ch: print("     ", key + ":", summ(ch[key]))
    extra = [k for k in ch if k not in ("check_id", "signal_id", "role", "operator", "population", "source", "semantics", "match_cardinality", "required_when", "prohibited_when", "effect_match")]
    if extra: print("      other:", extra)
