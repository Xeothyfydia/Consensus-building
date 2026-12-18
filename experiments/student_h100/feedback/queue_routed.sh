#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
s="${FORECAST_SCRATCH:?}"
out="$HOME/forecast-results/feedback-e09r-v1"
src="$HOME/forecast-results/feedback-2b-v1"
dir=experiments/student_h100/feedback
mkdir -p "$out/logs"
exec 8>"$out/submit.lock"
flock -n 8 || exit 1
if [[ -s "$out/feedback-e09r.zip" ]]; then echo 'Already complete'; exit 0; fi
active=$(squeue --me -h -n feedback-e09r -o '%i %T')
if [[ -n "$active" ]]; then echo "Already queued $active"; exit 0; fi
export OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
"$s/student-venv/bin/python" "$dir/routed.py" check
parent=$(squeue --me -h -n feedback-2b -o %i)
dep=()
if [[ "$parent" =~ ^[0-9]+$ ]]; then
    dep=(--dependency="afterok:$parent" --kill-on-invalid-dep=yes)
elif [[ -z "$parent" && -s "$src/feedback.zip" && -s "$src/trained.json" && -s "$src/adapter/adapter_model.safetensors" ]]; then
    echo "Feedback outputs already present"
else
    echo "Expected one feedback-2b job or complete feedback outputs. Found: $parent" >&2
    exit 1
fi
echo "Submitting feedback-e09r ${dep[*]}"
sbatch --export=ALL "${dep[@]}" --output="$out/logs/slurm-%j.log" "$dir/routed.sbatch"
