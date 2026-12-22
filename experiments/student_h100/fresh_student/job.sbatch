#!/bin/bash
#SBATCH --job-name=fresh-hist-2b
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
: "${FORECAST_SCRATCH:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1
export XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TMPDIR="$FORECAST_SCRATCH/tmp"
export TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache" PYTHONNOUSERSITE=1 OPENBLAS_NUM_THREADS=1
"$FORECAST_SCRATCH/student-venv/bin/python" -u experiments/student_h100/fresh_student/run.py run
