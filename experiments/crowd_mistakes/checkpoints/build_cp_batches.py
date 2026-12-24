"""Gated batches for the checkpoint check. Same batch composition for every arm (14 batches, seed 11), rows sorted
by checkpoint date inside each batch. Each row: id, forecast_as_of_utc, crowd_probability_yes, crowd_observed_at_utc,
input (question, rules, timeline, crowd price, verbatim from checkpoints.jsonl) and the arm's item fields.

Usage: python -X utf8 checkpoints/build_cp_batches.py OUT_DIR [--numeric-only | --ids=IDS_FILE] FIELD=JSONL [FIELD=JSONL ...]
--ids keeps only the listed row ids (one per line) and splits them into batches of about 25.
--rows=JSONL reads rows from that file instead of checkpoint_rows.jsonl (use with --ids).
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import jl  # noqa: E402

out = Path(sys.argv[1])
args = sys.argv[2:]
numeric_only = "--numeric-only" in args
items = dict(a.split("=", 1) for a in args if "=" in a and not a.startswith("--"))
data = {f: {r["id"]: r.get(f) for r in jl(p)} for f, p in items.items()}
rows = jl(next((a.split("=", 1)[1] for a in args if a.startswith("--rows=")), HERE / "checkpoint_rows.jsonl"))
ids = sorted(r["id"] for r in rows)
random.Random(11).shuffle(ids)
nb = 14
batch_of = {i: k % nb for k, i in enumerate(ids)}
if numeric_only:
    rows = [r for r in rows if r["numeric"]]
    nids = sorted(r["id"] for r in rows)
    random.Random(11).shuffle(nids)
    nb = 4
    batch_of = {i: k % nb for k, i in enumerate(nids)}
subset = next((a.split("=", 1)[1] for a in args if a.startswith("--ids=")), None)
if subset:
    keep = set(Path(subset).read_text().split())
    rows = [r for r in rows if r["id"] in keep]
    nids = sorted(r["id"] for r in rows)
    random.Random(11).shuffle(nids)
    nb = max(1, round(len(nids) / 25))
    batch_of = {i: k % nb for k, i in enumerate(nids)}
out.mkdir(parents=True, exist_ok=True)
batches = [[] for _ in range(nb)]
for r in rows:
    rec = {"id": r["id"], "forecast_as_of_utc": r["as_of_utc"], "crowd_probability_yes": r["crowd_probability"],
           "crowd_observed_at_utc": r["crowd_observed_at_utc"], "input": r["input"]}
    for f in items:
        rec[f] = data[f].get(r["id"])
    batches[batch_of[r["id"]]].append(rec)
for k, b in enumerate(batches, 1):
    b.sort(key=lambda r: (r["forecast_as_of_utc"], r["id"]))
    (out / f"batch_{k:02d}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in b), encoding="utf-8")
print({"batches": [len(b) for b in batches], "with_item": {f: sum(r[f] not in (None, [], {}, "") for b in batches for r in b) for f in items}})
