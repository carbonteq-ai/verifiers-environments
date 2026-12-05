#!/usr/bin/env bash
# Usage: run.sh <env-src-dir> <out.jsonl> [RESCORE_ONLY]
# One nice'd CPU container, no GPU, read-only mounts of the recorded data and payload.
set -eu
src=$1; out=$2; only=${3:-}
Q=/home/hammad/projects/rl/.posttrain/state/automationbench-muted-grpo
A=/home/hammad/projects/abenv-manifest-wt/manifest-fix-audit
sets="ab2=/q/ablation-2 ab5=/q/ablation-5 heldout=/q/heldout-ablation-3-s1/native-eval"
for i in $(seq 1 10); do sets="$sets r$i=/q/ablation-3-all/round-$i"; done
exec nice -n 15 docker run --rm --cpus 2 --network none --entrypoint /opt/posttrain/venv/bin/python \
  -v "$Q/payload:/r/payload:ro" -v "$Q/local/qualitative:/q:ro" -v "$src:/envsrc:ro" -v "$A:/a" \
  -e PYTHONPATH=/envsrc:/r/payload/runner/scripts/qualification -e RESCORE_ONLY="$only" -e PYTHONDONTWRITEBYTECODE=1 \
  posttrain-job:e976e727 -u /a/rescore.py "/a/out/$out" $sets
