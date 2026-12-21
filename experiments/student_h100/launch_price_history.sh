#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export HF_HOME=/opt/political-9b/hf UV_CACHE_DIR=/opt/political-9b/uv OPENBLAS_NUM_THREADS=1
py=/opt/political-9b/env/bin/python
test -x "$py" || { echo "Restore Political 9B environment first"; exit 1; }
target=/opt/political-9b/e24-peft
if [ ! -f "$target/peft/__init__.py" ]; then
  uv=$(command -v uv || echo /opt/political-9b/tools/bin/uv)
  "$uv" pip install --python "$py" --target "$target" --no-deps peft==0.19.1
fi
export PYTHONPATH="$target:${PYTHONPATH:-}"
exec "$py" -u price_history.py "$@"
