#!/bin/bash
#SBATCH --job-name=e09r-pair
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
root="$HOME/forecast-results/e09r-paired-v1"
exec 8>"$root/run.lock"
flock -n 8 || exit 1
"$FORECAST_SCRATCH/student-venv/bin/python" -Bu experiments/student_h100/e09r_pair/run.py run
