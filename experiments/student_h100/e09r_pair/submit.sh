#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
: "${FORECAST_SCRATCH:?}"
root="$HOME/forecast-results/e09r-paired-v1"
mkdir -p "$root/logs" "$FORECAST_SCRATCH/tmp"
exec 9>"$root/submit.lock"
flock -n 9 || exit 1
if [[ -s "$root/e09r-paired.zip" ]]; then echo "Already completed at $root"; exit 0; fi
jobs=$(squeue --me -h -n e09r-pair -o %i)
if [[ -n "$jobs" ]]; then echo "Already submitted $jobs"; exit 0; fi
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1 PYTHONNOUSERSITE=1 OPENBLAS_NUM_THREADS=1
export TMPDIR="$FORECAST_SCRATCH/tmp" XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache"
dependency=()
if [[ ! -s "$HOME/forecast-results/fresh-history-2b-v1/trained.json" ]]; then
  state=$(sacct -nX -j 931 -P -o JobID,State | awk -F'|' '$1=="931"{print $2}')
  case "$state" in
    RUNNING|PENDING|COMPLETING|CONFIGURING) dependency=(--dependency=afterok:931 --kill-on-invalid-dep=yes);;
    *) echo "Job 931 state $state. No verified trained.json found. Check the training log."; exit 1;;
  esac
  "$FORECAST_SCRATCH/student-venv/bin/python" -B experiments/student_h100/e09r_pair/run.py check
else
  "$FORECAST_SCRATCH/student-venv/bin/python" -B experiments/student_h100/e09r_pair/run.py preflight
fi
sbatch "${dependency[@]}" --export=ALL --output="$root/logs/slurm-%j.log" experiments/student_h100/e09r_pair/job.sbatch
