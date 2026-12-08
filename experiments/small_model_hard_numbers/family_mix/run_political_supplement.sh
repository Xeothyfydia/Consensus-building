#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export HF_HOME=/opt/teacher/huggingface
export HF_HUB_CACHE=/opt/teacher/huggingface/hub
export SETUPTOOLS_USE_DISTUTILS=local
exec /opt/teacher/venv/bin/python -u run_model_v2.py --model Qwen/Qwen3.5-9B --mode budget --inputs family_mix/inputs_political_supplement.jsonl --output-root family_mix/outputs_political_supplement
