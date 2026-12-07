#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export HF_HOME=/opt/teacher/huggingface
export HF_HUB_CACHE=/opt/teacher/huggingface/hub
export SETUPTOOLS_USE_DISTUTILS=local
exec /opt/teacher/venv/bin/python -u run_model_v2.py --model Qwen/Qwen3.5-9B --mode budget --inputs "$1" --output-root family_mix/outputs
