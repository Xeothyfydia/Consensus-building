#!/bin/bash
#SBATCH --job-name=e18-4b
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
s="${FORECAST_SCRATCH:?}"
out="$s/e18-4b-v1"
exec 9>"$out/run.lock"
flock -n 9 || exit 1
if [[ -s "$out/done.json" ]]; then echo 'E18-4B already complete'; exit 0; fi
export HF_HOME="$s/hf-cache" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export TMPDIR="$s/tmp" XDG_CACHE_HOME="$s/runtime-cache" TRITON_CACHE_DIR="$s/triton-cache"
export OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false
py="$s/student-venv/bin/python"
script=experiments/student_h100/e18/experiment.py
"$py" -u "$script" --train
"$py" -u "$script" --evaluate
