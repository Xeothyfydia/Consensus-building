#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
: "${FORECAST_SCRATCH:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1
logs="$HOME/forecast-results/e40-2b-v1/logs"
mkdir -p "$logs"
if [[ -f "$logs/../scores.json" ]]; then echo 'E40 results already exist'; exit 1; fi
jobs=$(squeue --me --noheader --name=e40-2b --format=%i)
if [[ -n "$jobs" ]]; then echo "E40 already queued $jobs"; exit 1; fi
"$FORECAST_SCRATCH/student-venv/bin/python" experiments/student_h100/e40.py --preflight
sbatch --export=ALL --output="$logs/slurm-%j.log" experiments/student_h100/e40.sbatch
