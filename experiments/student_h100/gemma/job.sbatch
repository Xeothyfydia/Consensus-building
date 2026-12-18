#!/bin/bash
#SBATCH --job-name=gemma-four
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
source experiments/student_h100/gemma/env.sh
k=$SLURM_ARRAY_TASK_ID
exec 9>"$out/G$k.lock"
flock -n 9 || exit 1
if [[ ! -s "$out/G$k/G$k.zip" ]]; then
    if (( k > 0 )); then "${runner[@]}" train "$k"; fi
    "${runner[@]}" evaluate "$k"
fi
for i in {0..4}; do
    if [[ ! -s "$out/G$i/G$i.zip" ]]; then exit 0; fi
done
"${runner[@]}" combine
