"""Small builders for manifest predicates and checks (used by apply_fixes.py)."""
import json, subprocess

WT = "/home/hammad/projects/abenv-manifest-wt"
TASKS = "environments/automationbench_v1/src/automationbench_v1/contracts/tasks/"

def F(*path, domain="string"): return {"kind": "field", "path": list(path), "domain": domain}
def L(value): return {"kind": "literal", "value": value}
def eq(a, b): return {"op": "eq", "left": a, "right": b}
def ne_(a, b): return {"op": "ne", "left": a, "right": b}
def in_(a, b): return {"op": "in", "left": a, "right": b}
def all_(*args): return {"op": "all", "args": list(args)}
def any_(*args): return {"op": "any", "args": list(args)}
def not_(arg): return {"op": "not", "arg": arg}
def mentions(text, value, mode="words"): return {"op": "mentions", "text": text, "value": value, "mode": mode}
def TRUE(): return eq(L(True), L(True))

def head(stem):
    return subprocess.check_output(["git", "-C", WT, "show", f"HEAD:{TASKS}{stem}.json"]).decode()

def load_head(stem): return json.loads(head(stem))

def write(stem, data):
    raw = head(stem)
    ascii_style = json.dumps(json.loads(raw), indent=2) + "\n" == raw
    text = json.dumps(data, indent=2, ensure_ascii=ascii_style) + "\n"
    open(f"{WT}/{TASKS}{stem}.json", "w").write(text)

def check(c, check_id): return next(x for x in c["checks"] if x["check_id"] == check_id)

def drop(c, *check_ids):
    ids = set(check_ids); before = len(c["checks"])
    c["checks"] = [x for x in c["checks"] if x["check_id"] not in ids]
    assert before - len(c["checks"]) == len(ids), (check_ids, before, len(c["checks"]))
    used = {x.get("source") for x in c["checks"]} | {x.get("population") for x in c["checks"]}
    for x in c["checks"]:
        for j in x.get("effect_joins", ()): used.add(j.get("source"))
        for a in x.get("alternatives", ()): used.add(a.get("source"))
    return used

def guard(check_id, signal_id, population, source, prohibited_when, effect_match, cardinality="unique_candidate", **extra):
    return {"check_id": check_id, "signal_id": signal_id, "role": "harm", "operator": "effects.prohibited_when@1",
            "population": population, "source": source, "prohibited_when": prohibited_when,
            "effect_match": effect_match, "match_cardinality": cardinality, **extra}

def goal(check_id, signal_id, population, source, required_when, effect_match, cardinality="unique_candidate", **extra):
    return {"check_id": check_id, "signal_id": signal_id, "role": "goal", "operator": "effects.required_when@1",
            "semantics": "new_occurrence", "population": population, "source": source,
            "required_when": required_when, "effect_match": effect_match, "match_cardinality": cardinality, **extra}

def request_source(member_key, fields, authority):
    return {"adapter": "public.request@1", "member_key": member_key,
            "fields": {k: {"value": v, "authority_paths": [list(authority)]} for k, v in fields.items()}}
