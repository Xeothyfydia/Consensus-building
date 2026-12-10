#!/bin/bash
#SBATCH --job-name=forecast-27b-pilot
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
set -eu
cd "$SLURM_SUBMIT_DIR"
nvidia-smi --query-gpu=name,memory.free --format=csv
python -u experiments/teacher_cpu_preflight/h100_pilot.py "${PILOT_OUTPUT:-$HOME/forecast-results/27b-pilot-v1}"
