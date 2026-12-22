#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
: "${FORECAST_SCRATCH:?}"
root="$HOME/forecast-results/e17c-2b-v1"
mkdir -p "$root/logs" "$FORECAST_SCRATCH/tmp"
exec 9>"$root/submit.lock"
flock -n 9 || { echo "Submission in progress"; exit 1; }
if [[ -s "$root/e17c.zip" ]]; then echo "Already scored at $root/e17c.zip"; exit 0; fi
jobs=$(squeue --me --noheader --name=e17c-2b --format=%i)
if [[ -n "$jobs" ]]; then echo "Already submitted $jobs"; exit 0; fi
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1 PYTHONNOUSERSITE=1 OPENBLAS_NUM_THREADS=1
"$FORECAST_SCRATCH/student-venv/bin/python" experiments/student_h100/e17c/run.py preflight
sbatch --export=ALL --output="$root/logs/slurm-%j.log" experiments/student_h100/e17c/job.sbatch
