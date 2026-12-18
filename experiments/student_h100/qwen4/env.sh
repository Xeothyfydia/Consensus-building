set -euo pipefail
s="${FORECAST_SCRATCH:?}"
out="$s/qwen-four-v1"
export HF_HOME="$s/hf-cache" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export TMPDIR="$s/tmp" XDG_CACHE_HOME="$s/runtime-cache" TRITON_CACHE_DIR="$s/triton-cache"
export OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false PYTHONNOUSERSITE=1
unset HF_TOKEN HUGGING_FACE_HUB_TOKEN
mkdir -p "$out/logs" "$TMPDIR" "$XDG_CACHE_HOME" "$TRITON_CACHE_DIR"
runner=("$s/student-venv/bin/python" -u experiments/student_h100/qwen4/four.py)
