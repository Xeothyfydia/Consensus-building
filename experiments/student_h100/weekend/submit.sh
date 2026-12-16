#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
: "${FORECAST_SCRATCH:?}"
root="$HOME/forecast-results/e17-weekend-v1"
mkdir -p "$root/logs" "$FORECAST_SCRATCH/tmp"
exec 9>"$root/submit.lock"
flock -n 9 || exit 1
if [[ -s "$root/e17.zip" ]]; then echo "Already completed at $root"; exit 0; fi
jobs=$(squeue --me -h -n e17-lock -o %i)
if [[ -n "$jobs" ]]; then echo "Already submitted $jobs"; exit 0; fi
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1 PYTHONNOUSERSITE=1 OPENBLAS_NUM_THREADS=1
export TMPDIR="$FORECAST_SCRATCH/tmp" XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache"
py="$FORECAST_SCRATCH/student-venv/bin/python"
test -s "$HF_HOME/hub/models--Qwen--Qwen3.5-2B/snapshots/15852e8c16360a2fea060d615a32b45270f8a8fc/config.json"
"$py" -B experiments/student_h100/weekend/e17.py check
state=$(sacct -nX -j 931 -P -o JobID,State | awk -F'|' '$1=="931"{print $2}')
dependency=()
case "$state" in
  RUNNING|PENDING|COMPLETING|CONFIGURING) dependency=(--dependency=afterok:931 --kill-on-invalid-dep=yes);;
  COMPLETED) "$py" -B experiments/student_h100/e09r_pair/run.py preflight;;
  *) echo "Check job 931, state $state"; exit 1;;
esac
sbatch "${dependency[@]}" --export=ALL --output="$root/logs/slurm-%j.log" experiments/student_h100/weekend/job.sbatch
