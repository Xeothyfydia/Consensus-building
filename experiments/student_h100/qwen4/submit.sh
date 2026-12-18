#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
source experiments/student_h100/qwen4/env.sh
exec 8>"$out/submit.lock"
flock -n 8 || exit 1
active=$(squeue -h --me --name=qwen-four -o %i)
if [[ -n "$active" ]]; then echo "Already queued $active"; exit 0; fi
tasks=()
for k in {0..4}; do
    if [[ ! -s "$out/Q$k/Q$k.zip" ]]; then tasks+=("$k"); fi
done
if (( ${#tasks[@]} == 0 )); then "${runner[@]}" combine; exit; fi
"${runner[@]}" check
array=$(IFS=,; echo "${tasks[*]}")
echo "Submitting $array one GPU at a time"
job=$(sbatch --parsable --array="$array%1" --export=ALL --output="$out/logs/slurm-%A_%a.log" experiments/student_h100/qwen4/job.sbatch)
job=${job%%;*}
echo "Submitted Qwen array $job"
sbatch --dependency="afternotok:$job" --kill-on-invalid-dep=yes --export=ALL \
    --output="$out/logs/recovery-%j.log" experiments/student_h100/qwen4/job.sbatch recover
