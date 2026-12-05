"""Host-side binding check for every recorded task (skips google_sheets/mailchimp paths, which need the env's nesting)."""
import gzip, json, hashlib, glob
Q = "/home/hammad/projects/rl/.posttrain/state/automationbench-muted-grpo/local/qualitative/"
D = "/home/hammad/projects/abenv-manifest-wt/environments/automationbench_v1/src/automationbench_v1/contracts/"
cat = json.load(open(D + "catalog.json"))["tasks"]
seen = {}
for f in [Q + "ablation-3-all/round-1/episodes.jsonl.gz", Q + "heldout-ablation-3-s1/native-eval/episodes.jsonl.gz"]:
    for line in gzip.open(f, "rt"):
        d = json.loads(line)["traces"][0]["task"]["data"]; seen[d["name"]] = d
for name, d in sorted(seen.items()):
    if name not in cat: print("NO-MANIFEST", name); continue
    c = json.load(open(D + cat[name]))
    src = {"task_evidence": {"initial": d["initial_state"], "prompt": d["prompt"]}}
    for b in c["bindings"]:
        if len(b["path"]) > 2 and b["path"][2] in ("google_sheets", "mailchimp"): continue
        if b["path"] == ["task_evidence", "initial"]: continue
        v = src
        try:
            for p in b["path"]: v = v[p]
        except Exception as e:
            print("MISSING", name, b["path"]); continue
        h = hashlib.sha256(json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
        if h != b["canonical_sha256"]: print("MISMATCH", name, b["path"])
