#!/usr/bin/env bash
# Full pipeline, meant to run inside the Docker image (see README).
# Usage: scripts/run_all.sh [run ...]   (default: the four low-resource datasets)
set -euo pipefail
cd "$(dirname "$0")/.."

RUNS=("$@")
[ ${#RUNS[@]} -eq 0 ] && RUNS=(kirnews filipino_2023 filipino_2024 kinnews swahili)

mkdir -p results/env
cp /opt/pip-freeze.txt results/env/pip-freeze.txt
{ python --version; uname -a; nproc; cat /opt/npc_gzip_commit.txt; } \
  > results/env/environment.txt 2>&1

bash scripts/prepare_data.sh
for run in "${RUNS[@]}"; do
  bash scripts/run_dataset.sh "$run"
done
python scripts/make_table.py
