#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
: "${FORECAST_SCRATCH:?}"
export FORECAST_SCRATCH HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1
export OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
root="$HOME/forecast-results/overnight-2b-v1"
py="$FORECAST_SCRATCH/student-venv/bin/python"
dir=experiments/student_h100/overnight
mkdir -p "$root/logs" "$FORECAST_SCRATCH/tmp"
exec 9>"$root/submit.lock"
flock -n 9 || { echo "Another submission in progress"; exit 1; }
arms=(e39 rationale probability)
indices=()
for i in 0 1 2; do
  arm=${arms[$i]}
  if [[ ! -s "$root/$arm/scores.json" ]]; then
    CUDA_VISIBLE_DEVICES="" "$py" "$dir/study.py" "$arm" preflight
    indices+=("$i")
  fi
done
if (( ! ${#indices[@]} )); then echo 'All runs already scored'; exit 0; fi
queue=$(squeue --me --array --noheader --format='%F %j %T')
pending=0
declare -A deps=()
while read -r id name state; do
  [[ -n "$id" ]] || continue
  if [[ "$name" == night-2b ]]; then echo "Already queued $id"; exit 1; fi
  if [[ "$state" == PENDING ]]; then ((pending+=1)); fi
  if [[ "$id" == 880 || "$id" == 888 ]]; then deps[$id]=1; fi
done <<< "$queue"
if ((pending + ${#indices[@]} > 10)); then echo "Queue would exceed 10"; exit 1; fi
opts=()
for id in 880 888; do
  if [[ -n ${deps[$id]:-} ]]; then opts+=("$id"); fi
done
dependency=()
if (( ${#opts[@]} )); then
  dependency=("--dependency=afterany:$(IFS=:; echo "${opts[*]}")")
fi
array=$(IFS=,; echo "${indices[*]}")
echo "Submitting $array%1 ${dependency[*]}"
sbatch --array="$array%1" "${dependency[@]}" --export=ALL --output="$root/logs/slurm-%A_%a.log" "$dir/overnight.sbatch"
