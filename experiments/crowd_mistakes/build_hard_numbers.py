"""Item 3: audit the hard-number data gathered on the user's computer and build the item field.

Raw parts (data/hard_numbers_raw/part_*.jsonl) hold, per numeric question, dated data points (series, source, value,
unit, observed, published, note) plus a summary and notes. Audit:
  - a data point is kept only if its published date is before the cutoff date (the crowd price's timestamp); a point
    published on the cutoff day is kept only when its note says it precedes the cutoff;
  - the gatherer's free-text "notes" are always dropped (they can mention what was excluded as post-cutoff);
  - the summary is kept only if no data point was dropped (it may describe dropped points otherwise).
Usage: python -X utf8 build_hard_numbers.py OUT_JSONL
"""
import html
import json
import sys
from pathlib import Path

from common import HERE, jl, questions, utc

qs = questions()
raw = {}
for p in sorted((HERE / "data" / "hard_numbers_raw").glob("part_*.jsonl")):
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(html.unescape(line))
            raw[r["id"]] = r
out, stats = {}, {"rows": 0, "points": 0, "kept": 0, "summaries_dropped": 0}
for qid, r in raw.items():
    cut = utc(qs[qid]["crowd_observed_at_utc"])
    cday = cut.date().isoformat()
    keep = []
    for d in r["data"]:
        pub = str(d.get("published") or "")[:10]
        ok = bool(pub) and (pub < cday or (pub == cday and "precedes" in (d.get("note") or "")))
        stats["points"] += 1
        if ok:
            keep.append({k: d[k] for k in ("series", "source", "value", "unit", "observed", "published", "note") if k in d})
    stats["kept"] += len(keep)
    rec = {"data_points": keep}
    if len(keep) == len(r["data"]) and r.get("summary"):
        rec["summary"] = r["summary"]
    else:
        stats["summaries_dropped"] += 1
    out[qid] = rec if keep else None
    stats["rows"] += 1
with open(sys.argv[1], "w", encoding="utf-8") as f:
    for qid in sorted(qs):
        f.write(json.dumps({"id": qid, "hard_numbers": out.get(qid)}, ensure_ascii=False) + "\n")
print(stats, "rows with data", sum(v is not None for v in out.values()))
