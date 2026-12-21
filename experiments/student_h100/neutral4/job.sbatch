#!/bin/bash
#SBATCH --job-name=neutral-four
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --cpus-per-task=8
#SBATCH --time=03:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
source experiments/student_h100/qwen4/env.sh
out="$s/neutral-four-v1"
cmd=("$s/student-venv/bin/python" -u experiments/student_h100/neutral4/compare.py)
case "$SLURM_ARRAY_TASK_ID" in
  0) prefix=G ;;
  1) prefix=Q ;;
  *) exit 2 ;;
esac
exec 9>"$out/$prefix.lock"
flock -n 9
for k in {0..4}; do
    name="$prefix$k"
    if [[ ! -s "$out/$name/$name.zip" ]]; then
        echo "Starting $name"
        "${cmd[@]}" infer "$name"
    fi
done
"${cmd[@]}" combine "$prefix"
exec 8>"$out/pack.lock"
flock 8
"${cmd[@]}" pack
