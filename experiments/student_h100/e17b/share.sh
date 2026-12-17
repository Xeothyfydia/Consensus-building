#!/usr/bin/env bash
set -euo pipefail
# Run at the root of the new, standalone E17B checkout on the H100 VM.
dst=experiments/student_h100/e17b/fresh
src="$HOME/forecast-results/fresh-history-2b-v1/adapter"
verify() {
  (cd "$1"
   sha256sum -c <<'HASHES'
eb540ed4f1ec3fe29d54b6175356bb9fcb6bb79863cc9abe381af2e1a2ab45ac  adapter_model.safetensors
1627e06c2ababd103d34c987601834257ba0a411c60866c6fc46d12c00633849  adapter_config.json
HASHES
  )
}
verify "$src"
mkdir -p "$dst"
cp -n "$src"/{adapter_config.json,adapter_model.safetensors} "$dst/"
verify "$dst"
git add -f -- "$dst"/{adapter_config.json,adapter_model.safetensors}
if ! git diff --cached --quiet -- "$dst"; then
 git -c user.name=Xeothyfydia -c user.email=Xeothyfydia@users.noreply.github.com commit -m 'Supply verified job 931 adapter for post-hoc A40 comparison' -- "$dst"/{adapter_config.json,adapter_model.safetensors}
fi
git push origin HEAD:refs/heads/codex/a40-e17b
