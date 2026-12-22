#!/bin/bash
#SBATCH --job-name=night-2b
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
arms=(e39 rationale probability)
arm=${arms[$SLURM_ARRAY_TASK_ID]}
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1
export TMPDIR="$FORECAST_SCRATCH/tmp" XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache"
export OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
py="$FORECAST_SCRATCH/student-venv/bin/python"
"$py" -c 'import torch; assert torch.cuda.device_count()==1 and "H100" in torch.cuda.get_device_name(0)'
for phase in train evaluate; do
  echo "$arm $phase $(date -u)"
  "$py" -u experiments/student_h100/overnight/study.py "$arm" "$phase"
done
