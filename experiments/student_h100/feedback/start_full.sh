#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
out="$HOME/forecast-results/a40-oakd-full-v1"
mkdir -p "$out" oakd_adapter
if [[ -s "$out/oakd-full.zip" ]]; then echo "$out/oakd-full.zip"; exit 0; fi
if [[ ! -s oakd_adapter/adapter_model.safetensors ]]; then
  git fetch --depth=1 origin refs/heads/codex/oakd-2b-weights-v1
  for f in adapter_config.json adapter_model.safetensors; do
    git show "FETCH_HEAD:$f" >"oakd_adapter/$f.tmp"
    mv "oakd_adapter/$f.tmp" "oakd_adapter/$f"
  done
fi
bash launch_full.sh preflight
nohup bash launch_full.sh run >>"$out/run.log" 2>&1 </dev/null &
echo "Started PID $!"
echo "Log: $out/run.log"
