#!/bin/bash
#SBATCH --job-name=small-pair
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --cpus-per-task=8
#SBATCH --time=04:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
source experiments/student_h100/qwen4/env.sh
out="$s/small-pair-v1"
cmd=("$s/student-venv/bin/python" -u experiments/student_h100/smallpair/study_pair.py)
i=$SLURM_ARRAY_TASK_ID
if (( i < 4 )); then prefix=S; else prefix=L; fi
k=$((i%4+1))
for n in 0 "$k"; do
    if (( n==0 && k!=1 )); then continue; fi
    name="$prefix$n"
    exec 9>"$out/$name.lock"
    flock -n 9
    if [[ ! -s "$out/$name/$name.zip" ]]; then
        echo "Starting $name"
        "${cmd[@]}" run "$name"
    fi
    exec 9>&-
done
"${cmd[@]}" combine
