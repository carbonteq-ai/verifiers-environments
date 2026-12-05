#!/usr/bin/env bash
# Usage: py.sh <environment-root (holds src/)> script.py args...   (one nice'd CPU container; /a = this directory)
set -eu
env=$1; shift
Q=/home/hammad/projects/rl/.posttrain/state/automationbench-muted-grpo
A=/home/hammad/projects/abenv-manifest-wt/manifest-fix-audit
exec nice -n 15 docker run --rm --cpus 2 --network none --entrypoint /opt/posttrain/venv/bin/python -w /a \
  -v "$Q/payload:/r/payload:ro" -v "$Q/local/qualitative:/q:ro" -v "$env:/env:ro" -v "$A:/a" \
  -e PYTHONPATH=/env/src:/r/payload/runner/scripts/qualification:/r/payload/engine/src -e ABCE_ENVIRONMENT=/env -e ABCE_CACHE=/a/.abce-cache \
  -e PYTHONDONTWRITEBYTECODE=1 -e MODE="${MODE:-new}" -e RESCORE_ONLY="${RESCORE_ONLY:-}" \
  posttrain-job:e976e727 -u "$@"
