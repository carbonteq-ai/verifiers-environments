"""Keep the installed-candidate bookkeeping consistent with the edited manifests:
manifest-drafts/tasks/<task>/draft.json must equal the installed file, and tests/installed_candidate_manifests.json pins
its sha256. Only tasks whose installed bytes differ from HEAD are touched."""
import hashlib, json, subprocess
WT = "/home/hammad/projects/abenv-manifest-wt/"
ENV = WT + "environments/automationbench_v1/"
cat = json.load(open(ENV + "src/automationbench_v1/contracts/catalog.json"))["tasks"]
pins_path = ENV + "tests/installed_candidate_manifests.json"
pins_raw = open(pins_path).read(); pins = json.loads(pins_raw)
changed = subprocess.check_output(["git", "-C", WT, "diff", "--name-only", "HEAD", "--", ENV + "src/automationbench_v1/contracts/tasks"]).decode().split()
for path in changed:
    stem = path.split("/")[-1][:-5]
    task = next(t for t, f in cat.items() if f == f"tasks/{stem}.json")
    raw = open(WT + path, "rb").read()
    d = ENV + f"manifest-drafts/tasks/{task}/draft.json"
    try:
        head = subprocess.check_output(["git", "-C", WT, "show", f"HEAD:environments/automationbench_v1/manifest-drafts/tasks/{task}/draft.json"])
        orig = subprocess.check_output(["git", "-C", WT, "show", "HEAD:" + path])
        if head == orig: open(d, "wb").write(raw); print("draft.json", task)
        else: print("draft.json differs from installed at HEAD; left alone", task)
    except subprocess.CalledProcessError:
        pass
    if task in pins:
        pins[task][1] = hashlib.sha256(raw).hexdigest(); print("pin", task)
open(pins_path, "w").write(json.dumps(pins, indent=2) + ("\n" if pins_raw.endswith("\n") else ""))
