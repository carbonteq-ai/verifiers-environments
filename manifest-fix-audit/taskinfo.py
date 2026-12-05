"""Print a task's prompt, system prompt and native assertions from the first recorded attempt. Usage: taskinfo.py task"""
import gzip, json, sys, glob
Q = "/home/hammad/projects/rl/.posttrain/state/automationbench-muted-grpo/local/qualitative/"
files = sorted(glob.glob(Q + "ablation-3-all/round-1/episodes.jsonl.gz")) + [Q + "heldout-ablation-3-s1/native-eval/episodes.jsonl.gz"]
for f in files:
    for line in gzip.open(f, "rt"):
        r = json.loads(line); t = r["traces"][0]
        if t["task"]["data"]["name"] != sys.argv[1]: continue
        d = t["task"]["data"]
        for m in d.get("prompt") or []:
            print("##", m.get("role")); print(m.get("content") if isinstance(m.get("content"), str) else json.dumps(m.get("content"))[:4000])
        print("## tools:", [x.get("name") for x in (t.get("tools") or [])][:80] if isinstance(t.get("tools"), list) else str(t.get("tools"))[:1500])
        for a in t["info"]["automationbench"]["assertions"]:
            print("  ", a["type"], json.dumps(a.get("params"))[:300])
        sys.exit()
