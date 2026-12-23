#!/usr/bin/env bash
# Run from anywhere in a checkout. All generated files go into a temporary folder.
set -eu
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
sha256sum --quiet -c SSEF/SHA256SUMS
python SSEF/reproduce.py --out "$scratch/results"
python - "$scratch/results" <<'PY'
import sys, pandas as pd
from pathlib import Path
for name in ('models.csv', 'effects.csv', 'checkpoints.csv', 'individual.csv', 'kd.csv', 'llama.csv', 'sensitivity200k.csv'):
    pd.testing.assert_frame_equal(pd.read_csv(Path(sys.argv[1])/name),
                                  pd.read_csv(Path('SSEF/data')/name), rtol=0, atol=1e-12)
PY
for study in weekend fresh_student e17de; do
  python "experiments/student_h100/$study/test_cpu.py"
done
for study in e17f e17g; do
  cp -r "SSEF/teachers/$study" "$scratch/$study"
  (cd "$scratch/$study" && python score.py >score.log)
  echo "$study teacher scoring completed"
done
echo "CPU checks passed"
