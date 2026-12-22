#!/bin/bash
#SBATCH --job-name=e13-2b
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
: "${FORECAST_SCRATCH:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1
export TMPDIR="$FORECAST_SCRATCH/tmp" XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache"
export OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
case "$SLURM_ARRAY_TASK_ID" in
  1) arm=equal ;;
  2) arm=sqrt ;;
  *) exit 2 ;;
esac
for phase in train evaluate; do
  echo "E13 $phase $(date -u)"
  "$FORECAST_SCRATCH/student-venv/bin/python" -u experiments/student_h100/e13/balance.py "$phase" "$arm"
done
