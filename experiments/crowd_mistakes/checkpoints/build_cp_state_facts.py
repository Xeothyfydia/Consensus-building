"""Item 6 for the checkpoint rows: audit the "state facts" (polls, ratings, filings, endorsements, official records)
gathered on the user's computer for non-numeric rows. Same leak rule as build_cp_hard_numbers.py, against each row's
own cutoff (crowd_observed_at_utc):
  - a fact is kept only if published before the cutoff date, or on the cutoff day when its note says it precedes
    the cutoff;
  - the gatherer's free-text "notes" are always dropped;
  - the summary is kept only if no fact was dropped.
--strip-late-source-dates (added for the sibling set, Dec 3 2026): a fact's "source" may cite a later Wikipedia
revision of a page that held the fact before the cutoff; that revision date (and any other ISO date on or after the
cutoff day) is removed from the source text, since even the date says the page was still being updated.
Usage: python -X utf8 checkpoints/build_cp_state_facts.py RAW_DIR OUT_JSONL [--strip-late-source-dates]
"""
import html
import json
import re
import sys
from pathlib import Path

CP = Path(__file__).resolve().parent
sys.path.insert(0, str(CP.parent))
from common import utc  # noqa: E402

rows = {r["id"]: r for f in ("checkpoint_rows.jsonl", "fresh_rows.jsonl", "third_rows.jsonl", "sibling_rows.jsonl") if (CP / f).exists()
        for r in map(json.loads, (CP / f).read_text(encoding="utf-8").splitlines()) if r}
raw = {}
for p in sorted(Path(sys.argv[1]).glob("part_*.jsonl")):
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(html.unescape(line))
            raw[r["id"]] = r
STRIP = "--strip-late-source-dates" in sys.argv
LATE = re.compile(r"\s*\(?(?:rev(?:ision)?\s+)?(20\d\d-\d\d-\d\d)(?:T[\d:]+Z)?\)?")


def clean_source(src, cday):
    if not STRIP or not src:
        return src
    return LATE.sub(lambda m: m.group(0) if m.group(1) < cday else "", src)


out, stats = {}, {"rows": 0, "facts": 0, "kept": 0, "summaries_dropped": 0, "sources_cleaned": 0}
for rid, r in raw.items():
    cday = utc(rows[rid]["crowd_observed_at_utc"]).date().isoformat()
    keep = []
    for d in r["data"]:
        pub = str(d.get("published") or "")[:10]
        stats["facts"] += 1
        if pub and (pub < cday or (pub == cday and "precedes" in (d.get("note") or ""))):
            f = {k: d[k] for k in ("fact", "source", "value", "observed", "published", "note") if k in d}
            if "source" in f:
                new = clean_source(f["source"], cday)
                stats["sources_cleaned"] += new != f["source"]
                f["source"] = new
            keep.append(f)
    stats["kept"] += len(keep)
    rec = {"facts": keep}
    if len(keep) == len(r["data"]) and r.get("summary"):
        rec["summary"] = r["summary"]
    else:
        stats["summaries_dropped"] += 1
    out[rid] = rec if keep else None
    stats["rows"] += 1
with open(sys.argv[2], "w", encoding="utf-8") as f:
    for rid in sorted(raw):
        f.write(json.dumps({"id": rid, "state_facts": out.get(rid)}, ensure_ascii=False) + "\n")
print(stats, "rows with data", sum(v is not None for v in out.values()))
