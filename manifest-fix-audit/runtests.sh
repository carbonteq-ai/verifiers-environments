#!/usr/bin/env bash
# Usage: runtests.sh <environment-root> pytest-args...   (nice'd CPU container, environment mounted read-only at /env)
env=$1; shift
exec nice -n 15 docker run --rm --cpus 2 --network none --entrypoint /opt/posttrain/venv/bin/python -w /env \
  -v "$env:/env:ro" -v /tmp/claude-1000/-home-hammad-projects-rl/ef7c15ca-0262-4bb5-956d-e2d19c8762ba/scratchpad/pyt:/pyt:ro -e PYTHONPATH=/env/src:/pyt -e PYTHONDONTWRITEBYTECODE=1 -e TZ=UTC \
  posttrain-job:e976e727 -m pytest -p no:cacheprovider -q "$@"
