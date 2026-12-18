#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
source experiments/student_h100/gemma/env.sh
exec 8>"$out/submit.lock"
flock -n 8 || exit 1
active=$(squeue -h --me --name=gemma-four -o %i)
if [[ -n "$active" ]]; then echo "Already queued $active"; exit 0; fi
tasks=()
for k in {0..4}; do
    if [[ ! -s "$out/G$k/G$k.zip" ]]; then tasks+=("$k"); fi
done
if (( ${#tasks[@]} == 0 )); then "${runner[@]}" combine; exit; fi
"${runner[@]}" check
array=$(IFS=,; echo "${tasks[*]}")
echo "Submitting $array one GPU at a time"
sbatch --array="$array%1" --export=ALL --output="$out/logs/slurm-%A_%a.log" experiments/student_h100/gemma/job.sbatch
