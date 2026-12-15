#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
: "${FORECAST_SCRATCH:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1 OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
root="$HOME/forecast-results/e13-2b-v1"
py="$FORECAST_SCRATCH/student-venv/bin/python"
test -x "$py"
mkdir -p "$root/logs" "$FORECAST_SCRATCH/tmp"
tasks=()
for item in 1:equal 2:sqrt; do
  arm="${item#*:}"
  if [[ -s "$root/$arm/scores.json" ]]; then continue; fi
  "$py" experiments/student_h100/e13/balance.py preflight "$arm"
  tasks+=("${item%:*}")
done
if (( ${#tasks[@]} == 0 )); then echo 'Already scored both arms'; exit 0; fi
jobs=$(squeue --me --noheader --format='%A %j')
dep=()
while read -r id name; do
  [[ -n "$id" ]] || continue
  if [[ "$id" == 878 && "$name" == e12-2b ]]; then
    dep=(--dependency=afterany:878)
  else
    echo "Other active job $id $name. Stopping before submission."
    exit 1
  fi
done <<<"$jobs"
ids=$(IFS=,; echo "${tasks[*]}")
sbatch "${dep[@]}" --array="$ids%1" --export=ALL --output="$root/logs/slurm-%A_%a.log" experiments/student_h100/e13/e13.sbatch
