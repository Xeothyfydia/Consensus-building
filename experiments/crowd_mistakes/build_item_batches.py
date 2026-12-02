"""Build gated forecast batches for one information item.

Base inputs are the long-background questions used in tests 3 and 4 (question, resolution criteria, ~2,000-token
background, crowd price), in the same 10-batch composition, sorted by forecast date for the next_row.py gate. The
item's data is added under one field. Expert views are NOT included, so each item is tested on its own.

Usage: python -X utf8 build_item_batches.py FIELD ITEM_JSONL OUT_DIR
  ITEM_JSONL lines: {"id": ..., FIELD: <data or null>, ...}
"""
import json
import sys
from pathlib import Path

from common import ZS, jl

field, item_path, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
item = {r["id"]: r.get(field) for r in jl(item_path)}
src = ZS / "blinded_inputs" / "mispricing"
out.mkdir(parents=True, exist_ok=True)
n = have = 0
for p in sorted(src.glob("batch_*.jsonl")):
    rows = sorted(jl(p), key=lambda r: (r["forecast_as_of_utc"], r["id"]))
    for r in rows:
        r[field] = item.get(r["id"])
        n += 1
        have += r[field] not in (None, [], {}, "")
    (out / p.name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
print({"rows": n, "rows_with_item": have})
