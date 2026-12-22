#!/bin/bash
set -euo pipefail
src="$HOME/forecast-results/feedback-2b-v1/adapter"
cd "$src"
echo '007d852b282177ec54d60a3026b960d84659e17e6a68179c05d8bc2aa2a266b2  adapter_model.safetensors
1627e06c2ababd103d34c987601834257ba0a411c60866c6fc46d12c00633849  adapter_config.json' | sha256sum -c -
tmp=$(mktemp -d)
cp adapter_model.safetensors adapter_config.json "$tmp/"
cd "$tmp"
git init -q
git add -- adapter_model.safetensors adapter_config.json
git -c user.name=Xeothyfydia -c user.email=Xeothyfydia@users.noreply.github.com commit -qm 'Transfer verified 2B OAKD adapter for A40'
git push https://github.com/Xeothyfydia/Consensus-building.git HEAD:refs/heads/codex/oakd-2b-weights-v1
