#!/bin/bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
s="${FORECAST_SCRATCH:?}"
out="$s/small-pair-v1"
mkdir -p "$out/logs" "$s/tmp"
exec 8>"$out/submit.lock"
flock -n 8
cmd=("$s/student-venv/bin/python" -u experiments/student_h100/smallpair/study_pair.py)
export TMPDIR="$s/tmp" OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false PYTHONNOUSERSITE=1
export HF_HUB_CACHE="$s/hf-cache/hub" HF_XET_CACHE="$s/hf-cache/xet" HF_HUB_DOWNLOAD_TIMEOUT=300
unset HF_HUB_OFFLINE TRANSFORMERS_OFFLINE
if [[ -z ${HF_TOKEN_PATH:-} && -s "$s/hf-cache/token" && ! -s "${HF_HOME:-$HOME/.cache/huggingface}/token" ]]; then export HF_TOKEN_PATH="$s/hf-cache/token"; fi
active=$(squeue --me -h -n small-pair -o %F)
if [[ -n $active ]]; then echo "Already queued $active"; exit 0; fi
wanted=""
for a in S L; do
    [[ ${1:-SL} == *"$a"* ]] || continue
    [[ -s "$out/$a-results.zip" ]] || wanted+="$a"
done
if [[ -z $wanted ]]; then "${cmd[@]}" combine; echo "No outstanding models for this selection"; exit; fi
parent=$(squeue --me -h -n neutral-four -o %F | sort -u | paste -sd:)
if [[ -z $parent && ! -s "$s/neutral-four-v1/neutral-four.zip" ]]; then
    echo "No active neutral-four array or finished archive. Check squeue and the neutral-four logs first."
    exit 1
fi
df -h "$s"
ready=$(mktemp "$out/check.XXXXXXXX")
trap 'rm -f "$ready"' EXIT
"${cmd[@]}" check "$wanted" "$ready"
unset HF_TOKEN HUGGING_FACE_HUB_TOKEN HF_TOKEN_PATH
verified=$(cat "$ready")
tasks=()
for i in {0..7}; do
    if (( i<4 )); then a=S; else a=L; fi
    [[ $verified == *"$a"* ]] || continue
    k=$((i%4+1))
    if [[ ! -s "$out/$a$k/$a$k.zip" || ( $k == 1 && ! -s "$out/${a}0/${a}0.zip" ) ]]; then
        tasks+=("$i")
    fi
done
"${cmd[@]}" combine
if (( ${#tasks[@]}==0 )); then exit 0; fi
parent=$(squeue --me -h -n neutral-four -o %F | sort -u | paste -sd:)
dep=()
if [[ -n $parent ]]; then
    dep=(--dependency="afterany:$parent")
elif [[ ! -s "$s/neutral-four-v1/neutral-four.zip" ]]; then
    echo "Prior array ended without a combined archive. Check its logs before resubmitting."
    exit 1
fi
array=$(IFS=,; echo "${tasks[*]}")
echo "Ready $verified (S=Qwen, L=Llama). Submitting ${array}%1 ${dep[*]}"
sbatch --array="${array}%1" "${dep[@]}" --export=ALL --output="$out/logs/slurm-%A_%a.log" experiments/student_h100/smallpair/job.sbatch
