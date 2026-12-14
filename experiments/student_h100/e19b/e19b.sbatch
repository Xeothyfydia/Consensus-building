#!/bin/bash
#SBATCH --job-name=e19b-2b
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=03:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
: "${FORECAST_SCRATCH:?}"
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1
export TMPDIR="$FORECAST_SCRATCH/tmp" XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache"
arm=control
if [[ "$SLURM_ARRAY_TASK_ID" == 2 ]]; then arm=e19b; fi
echo "Starting $arm"
for phase in train evaluate; do
  "$FORECAST_SCRATCH/student-venv/bin/python" -u experiments/student_h100/e19b/run.py "$phase" "$arm"
done
