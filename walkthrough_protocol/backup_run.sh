#!/usr/bin/env bash
# Backup a finished run to GitHub.
#
# Usage:
#   bash backup_run.sh run_P01_baseline_2026-05-21
#
# 會 git add runs/<run_id> + commit + push origin main。
# 失敗會立刻退出 + 印錯誤,不會 silent fail。
set -euo pipefail

RUN_ID="${1:-}"
if [ -z "$RUN_ID" ]; then
  echo "Usage: bash backup_run.sh <run_id>"
  echo "Example: bash backup_run.sh run_P01_baseline_2026-05-21"
  exit 1
fi

# Repo root = this script's parent (walkthrough_protocol's parent)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
RUN_DIR_REL="walkthrough_protocol/runs/${RUN_ID}"
RUN_DIR_ABS="${REPO_ROOT}/${RUN_DIR_REL}"

if [ ! -d "$RUN_DIR_ABS" ]; then
  echo "[backup] Run directory not found: ${RUN_DIR_ABS}"
  exit 1
fi

cd "$REPO_ROOT"

# Check the run dir has artefacts(避免 commit 空目錄)
n_files="$(find "$RUN_DIR_ABS" -type f | wc -l | tr -d ' ')"
if [ "$n_files" -eq 0 ]; then
  echo "[backup] Run dir is empty: ${RUN_DIR_ABS}"
  exit 1
fi

echo "[backup] Staging ${RUN_DIR_REL} (${n_files} files)"
git add "$RUN_DIR_REL"

# Skip if nothing changed (e.g. backed up already)
if git diff --cached --quiet; then
  echo "[backup] No changes staged — already backed up?"
  exit 0
fi

echo "[backup] Committing"
git commit -m "$(cat <<EOF
data(run): backup ${RUN_ID}
EOF
)"

echo "[backup] Pushing to origin/main"
git push origin main

echo "[backup] ✓ ${RUN_ID} backed up to GitHub"
