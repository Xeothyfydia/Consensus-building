#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
: "${FORECAST_SCRATCH:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1
root="$HOME/forecast-results/e19b-2b-v1"
if [[ -s "$root/scores.json" ]]; then echo "E19B already scored"; exit 1; fi
jobs=$(squeue --me --noheader --name=e19b-2b --format=%i)
if [[ -n "$jobs" ]]; then echo "E19B already queued $jobs"; exit 1; fi
"$FORECAST_SCRATCH/student-venv/bin/python" experiments/student_h100/e19b/run.py preflight control
mkdir -p "$root/logs"
sbatch --array=1-2%1 --export=ALL --output="$root/logs/slurm-%A_%a.log" experiments/student_h100/e19b/e19b.sbatch
