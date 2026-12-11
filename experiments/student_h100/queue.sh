#!/bin/bash
# Run on the VM login shell from the repository root.
set -eu
: "${FORECAST_SCRATCH:?Set the private forecast scratch directory}"
parent=${1:?Pass the Slurm array ID of the teacher run}
root=$(git rev-parse --show-toplevel)
cd "$root"
export FORECAST_SCRATCH HF_HOME="$FORECAST_SCRATCH/hf-cache" UV_CACHE_DIR="$FORECAST_SCRATCH/uv-cache" TMPDIR="$FORECAST_SCRATCH/tmp"
export PATH="$HOME/.local/bin:$PATH"
dir="$FORECAST_SCRATCH/students-v1"
mkdir -p "$dir/logs" "$TMPDIR"
exec 9>"$dir/submission.lock"
flock -n 9
envdir="$FORECAST_SCRATCH/student-venv"
if [[ ! -x "$envdir/bin/python" ]]; then uv venv --python "$root/.venv-27b/bin/python" "$envdir"; fi
uv pip install --python "$envdir/bin/python" 'torch==2.10.0' 'transformers==5.5.4' 'peft>=0.18,<0.20' accelerate
"$envdir/bin/python" -c 'from transformers import Trainer, Qwen3_5ForConditionalGeneration; from peft import LoraConfig'
"$envdir/bin/hf" download Qwen/Qwen3.5-2B --revision 15852e8c16360a2fea060d615a32b45270f8a8fc
for teacher in codex 27b; do
    ticket="$dir/$teacher.jobid"
    if [[ -s "$ticket" ]]; then
        parent=$(cat "$ticket")
        echo "$teacher already submitted as $parent"
        continue
    fi
    export STUDENT_TEACHER="$teacher"
    parent=$(sbatch --parsable --export=ALL --dependency="afterany:$parent" --array=1-2%1 \
        --job-name="student-$teacher" --output="$dir/logs/$teacher-%A_%a.log" experiments/student_h100/student.sbatch)
    parent=${parent%%;*}
    echo "$parent" > "$ticket"
    echo "$teacher student submitted as $parent"
done
