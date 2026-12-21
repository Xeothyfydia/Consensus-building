#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
source experiments/student_h100/qwen4/env.sh
out="$s/neutral-four-v1"
mkdir -p "$out/logs"
exec 8>"$out/submit.lock"
flock -n 8
active=$(squeue --me -h -n neutral-four -o %i)
if [[ -n "$active" ]]; then echo "Already queued $active"; exit 0; fi
cmd=("$s/student-venv/bin/python" -u experiments/student_h100/neutral4/compare.py)
"${cmd[@]}" check
tasks=()
[[ -s "$out/G-neutral.zip" ]] || tasks+=(0)
[[ -s "$out/Q-neutral.zip" ]] || tasks+=(1)
if (( ${#tasks[@]} == 0 )); then "${cmd[@]}" pack; exit; fi
array=$(IFS=,; echo "${tasks[*]}")
sbatch --array="$array%1" --export=ALL --output="$out/logs/slurm-%A_%a.log" experiments/student_h100/neutral4/job.sbatch
