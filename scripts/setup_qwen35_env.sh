#!/usr/bin/env bash
# One-time setup for the Qwen3.5 notebooks (notebooks/train_scalar_lora_qwen35_*_jupyterlab.ipynb).
# Qwen3.5 needs Python 3.11+ and transformers 5, so this builds a separate environment and registers
# it as the Jupyter kernel "Python 3.11 (Qwen3.5)". The server's own Python 3.8 setup is not changed.
#
# Usage:  DATA_ROOT=/opt/qwen35 bash scripts/setup_qwen35_env.sh
# DATA_ROOT holds the environment (~6 GB), uv's cache and the Hugging Face model cache
# (2B ~5 GB, 4B ~10 GB, 9B ~20 GB), so put it on a disk with 40+ GB free.
# Optional: INDEX_URL=... (default: pip's configured index)
set -euo pipefail

DATA_ROOT="${DATA_ROOT:-$HOME/qwen35}"
ENV_DIR="$DATA_ROOT/venv"
HF_HOME_DIR="$DATA_ROOT/huggingface"
export UV_CACHE_DIR="$DATA_ROOT/uv-cache"
export UV_PYTHON_INSTALL_DIR="$DATA_ROOT/python"
mkdir -p "$DATA_ROOT" "$HF_HOME_DIR"
FREE_GB="$(df -Pk "$DATA_ROOT" | awk 'NR==2 {print int($4 / 1048576)}')"
echo "== $DATA_ROOT has ${FREE_GB} GB free"
if [ "$FREE_GB" -lt 30 ]; then
  echo "Warning: under 30 GB free there. Rerun with DATA_ROOT set to a bigger disk, e.g. DATA_ROOT=/opt/qwen35" >&2
fi
INDEX_URL="${INDEX_URL:-$(python3 -m pip config get global.index-url 2>/dev/null || true)}"
INDEX_URL="${INDEX_URL:-https://pypi.org/simple}"
INDEX_HOST="$(python3 -c 'import sys, urllib.parse; print(urllib.parse.urlparse(sys.argv[1]).hostname)' "$INDEX_URL")"

echo "== Installing uv (package index: $INDEX_URL)"
python3 -m pip install -q --upgrade uv
# `python3 -m uv` cannot find the binary on Debian-style Pythons (it lands in /usr/local/bin), so look for it directly.
UV_BIN="$(command -v uv || true)"
for candidate in /usr/local/bin/uv "$HOME/.local/bin/uv" /root/.local/bin/uv; do
  if [ -z "$UV_BIN" ] && [ -x "$candidate" ]; then UV_BIN="$candidate"; fi
done
if [ -z "$UV_BIN" ]; then
  echo "uv was installed but its program was not found. Run: find / -name uv -type f 2>/dev/null | head" >&2
  exit 1
fi
echo "Using $UV_BIN"
UV=("$UV_BIN")

echo "== Python 3.11 environment at $ENV_DIR"
"${UV[@]}" python install 3.11
"${UV[@]}" venv --allow-existing --python 3.11 "$ENV_DIR"

install() {
  "${UV[@]}" pip install --python "$ENV_DIR/bin/python" --index-url "$INDEX_URL" --allow-insecure-host "$INDEX_HOST" "$@"
}

echo "== Packages"
install "torch==2.7.1" "transformers==5.24.1" "peft==0.22.0" "accelerate==1.16.0" scikit-learn ipykernel setuptools

if [ "${SKIP_GPU_CHECK:-0}" != "1" ]; then
  echo "== GPU check"
  "$ENV_DIR/bin/python" - <<'EOF'
import torch
assert torch.cuda.is_available(), "PyTorch cannot see the GPU"
print("GPU OK:", torch.cuda.get_device_name(), "| torch", torch.__version__, "| CUDA", torch.version.cuda)
EOF

  echo "== Optional fast kernel for Qwen3.5's linear-attention layers"
  if install "flash-linear-attention==0.6.0" && "$ENV_DIR/bin/python" - <<'EOF'
import torch
import torch.nn.functional as F
from fla.ops.gated_delta_rule import chunk_gated_delta_rule

B, T, H, K = 2, 300, 4, 64
q, k, v = (torch.randn(B, T, H, K, device="cuda", dtype=torch.bfloat16, requires_grad=True) for _ in range(3))
g = F.logsigmoid(torch.randn(B, T, H, device="cuda")).requires_grad_()
beta = torch.rand(B, T, H, device="cuda", dtype=torch.bfloat16).requires_grad_()
o, _ = chunk_gated_delta_rule(q, k, v, g=g, beta=beta, use_qk_l2norm_in_kernel=True)
o.float().sum().backward()
torch.cuda.synchronize()
assert torch.isfinite(o).all()
print("flash-linear-attention OK")
EOF
  then
    echo "Using flash-linear-attention."
  else
    echo "flash-linear-attention did not work on this GPU; removing it. The notebooks use the slower built-in path."
    "${UV[@]}" pip uninstall --python "$ENV_DIR/bin/python" flash-linear-attention fla-core || true
  fi
fi

echo "== Jupyter kernel"
"$ENV_DIR/bin/python" -m ipykernel install --user --name qwen35 --display-name "Python 3.11 (Qwen3.5)" --env HF_HOME "$HF_HOME_DIR"
echo "Models will download to $HF_HOME_DIR"
echo "Done. In JupyterLab, open a Qwen3.5 notebook and choose Kernel > Change Kernel > Python 3.11 (Qwen3.5)."
