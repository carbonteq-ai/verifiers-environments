"""Re-point feedback drafts at the new scoring-manifest digests and write a patched shadow-catalog copy.
Usage: update_drafts.py digests-base.json digests-new.json
- edits environments/automationbench_v1/manifest-drafts/tasks/<task>/feedback-draft.json (only scoring_manifest_sha256)
- writes manifest-fix-audit/training120-shadow.patched.json (payload copy with those drafts and their sha256)"""
import json, sys, hashlib, re
WT = "/home/hammad/projects/abenv-manifest-wt/environments/automationbench_v1/manifest-drafts/tasks/"
base, new = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
changed = {t: (base.get(t), new[t]) for t in new if base.get(t) != new[t]}
updated = {}
for t, (old, d) in sorted(changed.items()):
    p = WT + t + "/feedback-draft.json"
    try: raw = open(p).read()
    except FileNotFoundError: print("no draft", t); continue
    if f'"scoring_manifest_sha256": "{old}"' not in raw: print("draft not bound to old digest", t); continue
    raw2 = raw.replace(f'"scoring_manifest_sha256": "{old}"', f'"scoring_manifest_sha256": "{d}"')
    open(p, "w").write(raw2); updated[t] = raw2; print("draft", t, old[:8], "->", d[:8])
cat = json.load(open("/home/hammad/projects/rl/.posttrain/state/automationbench-muted-grpo/payload/training120-shadow.json"))
for e in cat["entries"]:
    t = e["packet"]["task"]
    if t in changed and e["packet"].get("scoring_manifest_sha256") == changed[t][0]:
        e["packet"]["scoring_manifest_sha256"] = changed[t][1]
    if t in changed and e.get("status") == "public_draft":
        old_d, new_d = changed[t]
        text = updated.get(t) or e["draft"].replace(f'"scoring_manifest_sha256": "{old_d}"', f'"scoring_manifest_sha256": "{new_d}"')
        if text != e["draft"]:
            e["draft"] = text; e["draft_sha256"] = hashlib.sha256(text.encode()).hexdigest(); print("catalog draft", t)
open("/home/hammad/projects/abenv-manifest-wt/manifest-fix-audit/training120-shadow.patched.json", "w").write(json.dumps(cat, indent=2) + "\n")
print("changed manifests", len(changed), "drafts updated", len(updated))
