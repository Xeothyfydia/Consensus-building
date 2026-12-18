#!/bin/bash
#SBATCH --job-name=feedback-e09r
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --cpus-per-task=8
#SBATCH --time=01:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
s="${FORECAST_SCRATCH:?}"
out="$HOME/forecast-results/feedback-e09r-v1"
exec 9>"$out/run.lock"
flock -n 9 || exit 1
if [[ -s "$out/feedback-e09r.zip" ]]; then echo 'Already completed'; exit 0; fi
export HF_HOME="$s/hf-cache" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export TMPDIR="$s/tmp" XDG_CACHE_HOME="$s/runtime-cache" TRITON_CACHE_DIR="$s/triton-cache"
export OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false PYTHONNOUSERSITE=1
"$s/student-venv/bin/python" -u experiments/student_h100/feedback/routed.py run
