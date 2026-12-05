"""Show write-ish tool calls of recorded attempts. Usage: calls.py task [succ|fail|all] [toolsubstr] [max]"""
import gzip, json, sys, glob
Q = "/home/hammad/projects/rl/.posttrain/state/automationbench-muted-grpo/local/qualitative/"
sets = [(f"r{d.split('-')[-1]}", d) for d in sorted(glob.glob(Q + "ablation-3-all/round-*"))] + [("heldout", Q + "heldout-ablation-3-s1/native-eval"), ("ab2", Q + "ablation-2"), ("ab5", Q + "ablation-5")]
task, which = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "all")
sub = sys.argv[3] if len(sys.argv) > 3 else ""
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 99
n = 0
for name, d in sets:
    outs = {o["episode_id"]: o for o in json.load(open(d + "/outcomes.json"))}
    for line in gzip.open(d + "/episodes.jsonl.gz", "rt"):
        r = json.loads(line); t = r["traces"][0]
        if t["task"]["data"]["name"] != task: continue
        s = (outs.get(r["id"]) or {}).get("success")
        if which == "succ" and s != 1 or which == "fail" and s == 1: continue
        n += 1
        if n > mx: sys.exit()
        print("=====", name, r["id"], "success", s)
        for node in t["nodes"]:
            m = node.get("message") or {}
            for c in (m.get("tool_calls") or []) if m.get("role") == "assistant" else []:
                nm = c.get("name") or (c.get("function") or {}).get("name")
                if sub and sub not in nm: continue
                print("  ", nm, str(c.get("arguments") or (c.get("function") or {}).get("arguments"))[:600])
