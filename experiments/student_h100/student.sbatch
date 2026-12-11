#!/bin/bash
#SBATCH --job-name=forecast-student
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
set -eu
cd "$SLURM_SUBMIT_DIR"
: "${FORECAST_SCRATCH:?}" "${STUDENT_TEACHER:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1
export TMPDIR="$FORECAST_SCRATCH/tmp" XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache"
"$FORECAST_SCRATCH/student-venv/bin/python" -u experiments/student_h100/train.py "$STUDENT_TEACHER" "$HOME/forecast-results/27b-full-v1" "$FORECAST_SCRATCH/students-v1"
