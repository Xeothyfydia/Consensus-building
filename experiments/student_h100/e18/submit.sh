#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
s="${FORECAST_SCRATCH:?Set FORECAST_SCRATCH to the student scratch directory}"
export FORECAST_SCRATCH HF_HOME="$s/hf-cache" TMPDIR="$s/tmp" OPENBLAS_NUM_THREADS=1
export HF_HUB_DOWNLOAD_TIMEOUT=300 HF_HUB_DISABLE_XET=1
unset HF_HUB_OFFLINE TRANSFORMERS_OFFLINE
py="$s/student-venv/bin/python"
dir=experiments/student_h100/e18
out="$s/e18-4b-v1"
mkdir -p "$out/logs" "$TMPDIR"
exec 8>"$out/submit.lock"
flock -n 8 || { echo 'Submission already in progress'; exit 1; }
if [[ -s "$out/done.json" ]]; then echo 'E18-4B already complete'; exit 0; fi
active=$(squeue --me --noheader --name=e18-4b -o '%i %T')
if [[ -n "$active" ]]; then echo "Already submitted $active"; exit 0; fi
"$py" -u "$dir/experiment.py" --check
"$py" -u "$dir/experiment.py" --cache
sbatch --export=ALL --array=1-2%1 --output="$out/logs/slurm-%A_%a.log" "$dir/job.sbatch"
