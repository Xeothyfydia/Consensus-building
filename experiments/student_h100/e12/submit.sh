#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
: "${FORECAST_SCRATCH:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1
export PYTHONNOUSERSITE=1
root="$HOME/forecast-results/e12-2b-v1"
if [[ -s "$root/scores.json" ]]; then echo "E12 already scored"; exit 1; fi
jobs=$(squeue --me --noheader --name=e12-2b --format=%i)
if [[ -n "$jobs" ]]; then echo "E12 already queued $jobs"; exit 1; fi
py="$FORECAST_SCRATCH/student-venv/bin/python"
if [[ ! -x "$py" ]]; then echo "Missing student Python: $py"; exit 1; fi
"$py" experiments/student_h100/e12/probability.py preflight
mkdir -p "$root/logs" "$FORECAST_SCRATCH/tmp"
sbatch --export=ALL --output="$root/logs/slurm-%j.log" experiments/student_h100/e12/e12.sbatch
