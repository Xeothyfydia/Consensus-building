#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
s="${FORECAST_SCRATCH:?}"
export FORECAST_SCRATCH OPENBLAS_NUM_THREADS=1 PYTHONNOUSERSITE=1
out="$HOME/forecast-results/e18-follow-v1"
mkdir -p "$out/logs"
exec 8>"$out/submit.lock"
flock -n 8 || exit 1
if [[ -s "$out/e18-follow.zip" ]]; then echo 'Already completed'; exit 0; fi
active=$(squeue --me -h -n e18-follow -o '%i %T')
if [[ -n "$active" ]]; then echo "Already queued $active"; exit 0; fi
dir=experiments/student_h100/e18
"$s/student-venv/bin/python" "$dir/follow.py" check
dep=()
parent=$(squeue --me --array -h -n e18-4b -o '%i')
if grep -Eq '^995_[12]$' <<<"$parent"; then
    dep=(--dependency=afterany:995)
elif [[ ! -s "$s/e18-4b-v1/done.json" ]]; then
    echo 'No active E18 array 995 or completion marker. Check sacct -X -j 995.' >&2
    exit 1
fi
echo "Submitting E18 follow-up ${dep[*]}"
sbatch --export=ALL "${dep[@]}" --output="$out/logs/slurm-%j.log" "$dir/follow.sbatch"
