#!/usr/bin/env bash
set -euo pipefail

REPO="${1:-/home/pengtao/robotics/repos/unitree_rl_mjlab}"

if [[ ! -d "$REPO/.git" ]]; then
  echo "ERROR: not a git repository: $REPO" >&2
  exit 2
fi

cd "$REPO"

echo "timestamp=$(date --iso-8601=seconds)"
echo "repo=$REPO"
echo "branch=$(git branch --show-current)"
echo "commit=$(git rev-parse HEAD)"
echo "describe=$(git describe --always --dirty --broken 2>/dev/null || true)"

echo
echo "===== status --short ====="
git status --short

echo
echo "===== tracked unstaged ====="
git diff --name-status

echo
echo "===== staged ====="
git diff --cached --name-status

echo
echo "===== recent commits ====="
git log --oneline --decorate -5

echo
echo "===== evaluator SHA ====="
if [[ -f scripts/evaluate.py ]]; then
  sha256sum scripts/evaluate.py
else
  echo "MISSING scripts/evaluate.py"
fi

echo
echo "===== preserved untracked assets ====="
for p in \
  bench_logs \
  evaluation \
  go2_eval_api_probe.txt \
  go2_eval_core_probe.txt \
  scripts/evaluate_v01_smoke.py \
  scripts/evaluate_v02_before_sensor_order_fix.py \
  scripts/evaluate_v02_before_site_fix.py
do
  if [[ -e "$p" ]]; then
    echo "PRESENT $p"
  else
    echo "ABSENT  $p"
  fi
done
