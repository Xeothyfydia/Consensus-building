#!/bin/bash
#SBATCH --job-name=qwen-four
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
source experiments/student_h100/qwen4/env.sh
run_one() (
    k=$1
    exec 9>"$out/Q$k.lock"
    flock -n 9 || exit 1
    if [[ -s "$out/Q$k/Q$k.zip" ]]; then exit 0; fi
    if (( k > 0 )); then "${runner[@]}" train "$k" || exit 1; fi
    "${runner[@]}" evaluate "$k" || exit 1
)
if [[ ${1:-} == recover ]]; then
    failed=0
    for k in {0..4}; do run_one "$k" || failed=1; done
    if (( failed )); then exit 1; fi
else
    run_one "$SLURM_ARRAY_TASK_ID"
fi
for i in {0..4}; do
    if [[ ! -s "$out/Q$i/Q$i.zip" ]]; then exit 0; fi
done
"${runner[@]}" combine
