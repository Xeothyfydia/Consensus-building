#!/usr/bin/env bash
# One-time setup for notebooks/teacher_rationales_jupyterlab.ipynb (the teacher step of the
# teacher-rationale experiment). It builds a separate environment with vLLM, which generates
# long written reasoning many times faster than plain transformers, and registers it as the
# Jupyter kernel "Python 3.12 (teacher vLLM)". Nothing else on the server changes.
#
# Usage:  DATA_ROOT=/opt/teacher bash scripts/setup_teacher_env.sh
# DATA_ROOT holds the environment (~10 GB), uv's cache and the Hugging Face model cache
# (Qwen3.5-27B-FP8 is ~30 GB), so it must be on the big disk, not the 5 GB home volume.
# Optional: VLLM_SPEC=vllm==X.Y.Z to change the pinned version; INDEX_URL=... (default: pip's configured index)
#
# Why vLLM 0.19.1: the server's NVIDIA driver supports CUDA 12.2. vLLM 0.19.1 (April 2026) is the newest
# release whose PyTorch (2.10.0) is built for CUDA 12.8, which runs on a 12.x driver; vLLM 0.20 and later
# use PyTorch 2.11+, built for CUDA 13, which fails with "The NVIDIA driver on your system is too old".
# 0.19.1 already supports Qwen3.5 and runs FP8 checkpoints on the A40 through its Marlin kernels.
set -euo pipefail

DATA_ROOT="${DATA_ROOT:-/opt/teacher}"
ENV_DIR="$DATA_ROOT/venv"
HF_HOME_DIR="$DATA_ROOT/huggingface"
VLLM_SPEC="${VLLM_SPEC:-vllm==0.19.1}"
export UV_CACHE_DIR="$DATA_ROOT/uv-cache"
export UV_PYTHON_INSTALL_DIR="$DATA_ROOT/python"
mkdir -p "$DATA_ROOT" "$HF_HOME_DIR"
FREE_GB="$(df -Pk "$DATA_ROOT" | awk 'NR==2 {print int($4 / 1048576)}')"
echo "== $DATA_ROOT has ${FREE_GB} GB free"
if [ "$FREE_GB" -lt 60 ]; then
  echo "Warning: under 60 GB free there. Rerun with DATA_ROOT on a bigger disk, e.g. DATA_ROOT=/opt/teacher" >&2
fi
INDEX_URL="${INDEX_URL:-$(python3 -m pip config get global.index-url 2>/dev/null || true)}"
INDEX_URL="${INDEX_URL:-https://pypi.org/simple}"
INDEX_HOST="$(python3 -c 'import sys, urllib.parse; print(urllib.parse.urlparse(sys.argv[1]).hostname)' "$INDEX_URL")"

echo "== Finding uv (package index: $INDEX_URL)"
UV_BIN="$(command -v uv || true)"
for candidate in /usr/local/bin/uv "$HOME/.local/bin/uv" /root/.local/bin/uv; do
  if [ -z "$UV_BIN" ] && [ -x "$candidate" ]; then UV_BIN="$candidate"; fi
done
if [ -z "$UV_BIN" ]; then
  python3 -m pip install -q --upgrade uv
  for candidate in /usr/local/bin/uv "$HOME/.local/bin/uv" /root/.local/bin/uv; do
    if [ -z "$UV_BIN" ] && [ -x "$candidate" ]; then UV_BIN="$candidate"; fi
  done
fi
[ -n "$UV_BIN" ] || { echo "Could not find uv after installing it." >&2; exit 1; }
echo "Using $UV_BIN"

echo "== Python 3.12 environment at $ENV_DIR"
"$UV_BIN" python install 3.12
"$UV_BIN" venv --allow-existing --python 3.12 "$ENV_DIR"

install() {
  "$UV_BIN" pip install --python "$ENV_DIR/bin/python" --index-url "$INDEX_URL" --allow-insecure-host "$INDEX_HOST" "$@"
}

echo "== Packages ($VLLM_SPEC brings its own PyTorch)"
install "$VLLM_SPEC" "torch==2.10.0" scikit-learn ipykernel huggingface_hub

echo "== GPU check"
SETUPTOOLS_USE_DISTUTILS=local "$ENV_DIR/bin/python" - <<'EOF'
import torch, vllm
from vllm import LLM  # imports setuptools, which fails if SETUPTOOLS_USE_DISTUTILS=stdlib on Python 3.12
assert torch.cuda.is_available(), "PyTorch cannot see the GPU (the driver may be too old for this PyTorch build)"
x = torch.randn(512, 512, device="cuda", dtype=torch.bfloat16)
torch.cuda.synchronize(); assert torch.isfinite(x @ x).all()
print("GPU OK:", torch.cuda.get_device_name(), "| torch", torch.__version__, "| CUDA", torch.version.cuda, "| vLLM", vllm.__version__)
EOF

echo "== Jupyter kernel"
"$ENV_DIR/bin/python" -m ipykernel install --user --name teacher-vllm --display-name "Python 3.12 (teacher vLLM)" \
  --env HF_HOME "$HF_HOME_DIR" --env VLLM_CACHE_ROOT "$DATA_ROOT/vllm-cache" --env SETUPTOOLS_USE_DISTUTILS local
echo "Models will download to $HF_HOME_DIR"
echo "Done. Open notebooks/teacher_rationales_jupyterlab.ipynb and choose Kernel > Change Kernel > Python 3.12 (teacher vLLM)."
