#!/bin/bash
#SBATCH --job-name=forecast-27b-full
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00
set -eu
cd "$SLURM_SUBMIT_DIR"
: "${FORECAST_SCRATCH:?Set FORECAST_SCRATCH to the private directory holding hf-cache}"
source .venv-27b/bin/activate
export HF_HOME="$FORECAST_SCRATCH/hf-cache" HF_HUB_OFFLINE=1
export XDG_CACHE_HOME="$FORECAST_SCRATCH/runtime-cache" TRITON_CACHE_DIR="$FORECAST_SCRATCH/triton-cache" TMPDIR="$FORECAST_SCRATCH/tmp"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" "$TRITON_CACHE_DIR"
out="$HOME/forecast-results/27b-full-v1"
mkdir -p "$out"
# Stop further array tasks after a normal Python failure. Slurm timeouts can resume.
if [[ -e "$out/failed-job" ]]; then
    echo "See failed job $(cat "$out/failed-job") before retrying." >&2
    exit 1
fi
if python -u experiments/teacher_cpu_preflight/h100_weekend.py "$out" "$HOME/forecast-results/27b-pilot-v1"; then
    exit 0
else
    status=$?
    if (( status < 128 )); then echo "$SLURM_JOB_ID" > "$out/failed-job"; fi
    exit "$status"
fi
