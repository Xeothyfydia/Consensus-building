#!/usr/bin/env bash
# Use a dedicated scratch directory on the Jupyter pod, keeping model weights off home.
set -euo pipefail
d="${DATA_ROOT:-/opt/political-9b}"
mkdir -p "$d"/{tmp,hf}
df -h "$d"
export TMPDIR="$d/tmp" UV_CACHE_DIR="$d/uv" UV_PYTHON_INSTALL_DIR="$d/python"
uv=$(command -v uv || true)
if [[ -z "$uv" ]]; then
  uv="$d/tools/bin/uv"
  if [[ ! -x "$uv" ]]; then
    python3 -m pip install --no-cache-dir --target "$d/tools" uv
  fi
fi
"$uv" venv --python 3.12 --managed-python --allow-existing "$d/env"
py="$d/env/bin/python"
"$uv" pip install --python "$py" 'torch==2.10.0' 'transformers==5.5.4' accelerate safetensors ipykernel
"$py" -c 'import torch, transformers; print(torch.__version__, transformers.__version__, torch.cuda.get_device_name(0))'
"$py" -m ipykernel install --user --name political-9b-a40 --display-name "Political 9B (A40)" --env HF_HOME "$d/hf" --env TMPDIR "$d/tmp" --env SETUPTOOLS_USE_DISTUTILS local
