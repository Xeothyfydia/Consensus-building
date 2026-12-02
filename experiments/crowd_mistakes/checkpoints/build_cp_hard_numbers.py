"""Item 3 for the checkpoint rows: audit the hard-number data gathered on the user's computer.

Same leak rule as build_hard_numbers.py, applied against each checkpoint row's own cutoff (crowd_observed_at_utc):
  - a data point is kept only if published before the cutoff date, or on the cutoff day when its note says it
    precedes the cutoff;
  - the gatherer's free-text "notes" are always dropped;
  - the summary is kept only if no data point was dropped.
Usage: python -X utf8 checkpoints/build_cp_hard_numbers.py OUT_JSONL
"""
import html
import json
import sys
from pathlib import Path

from common import utc

CP = Path(__file__).resolve().parent
rows = {r["id"]: r for r in map(json.loads, (CP / "checkpoint_rows.jsonl").read_text(encoding="utf-8").splitlines()) if r}
raw = {}
for p in sorted((CP / "hard_numbers_raw").glob("part_*.jsonl")):
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(html.unescape(line))
            raw[r["id"]] = r
out, stats = {}, {"rows": 0, "points": 0, "kept": 0, "summaries_dropped": 0}
for rid, r in raw.items():
    cday = utc(rows[rid]["crowd_observed_at_utc"]).date().isoformat()
    keep = []
    for d in r["data"]:
        pub = str(d.get("published") or "")[:10]
        stats["points"] += 1
        if pub and (pub < cday or (pub == cday and "precedes" in (d.get("note") or ""))):
            keep.append({k: d[k] for k in ("series", "source", "value", "unit", "observed", "published", "note") if k in d})
    stats["kept"] += len(keep)
    rec = {"data_points": keep}
    if len(keep) == len(r["data"]) and r.get("summary"):
        rec["summary"] = r["summary"]
    else:
        stats["summaries_dropped"] += 1
    out[rid] = rec if keep else None
    stats["rows"] += 1
with open(sys.argv[1], "w", encoding="utf-8") as f:
    for rid in sorted(rows):
        if rows[rid]["numeric"]:
            f.write(json.dumps({"id": rid, "hard_numbers": out.get(rid)}, ensure_ascii=False) + "\n")
print(stats, "rows with data", sum(v is not None for v in out.values()))
