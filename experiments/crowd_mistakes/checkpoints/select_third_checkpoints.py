"""Third fresh set: targeted state facts on mid-priced checkpoints (user chose this Dec 3 2026).

Pre-registered before any fact gathering (Dec 3 2026), after the descriptive finding that state facts gained on crowd
prices of 0.3-0.9 and on checkpoints before the last one (RESULTS.md, "Cheap model-free rules"):
- Rows: every checkpoint of a non-midterm, non-numeric event that is not in checkpoint_rows.jsonl or fresh_rows.jsonl,
  with 5+ timeline entries, crowd price between 0.10 and 0.90, not the event's last checkpoint, at least 14 days from
  any checkpoint of the same event used before, and for validation/test events at least 7 days from the original
  250-question cutoff. At most 2 rows per event, at least 14 days apart, drawn at random (seed 11).
- Primary test: state facts vs crowd on all rows, Brier; passes if the difference is below zero and the 95% interval
  clustered by event excludes zero. Family-clustered interval also reported.
- Secondary: political rows; crowd 0.3-0.9 rows; by split.
- Same gathering instructions, leak filter (build_cp_state_facts.py) and blinded one-row-at-a-time forecasters as the
  fresh retest.
Ids are t001... in random order; id -> checkpoint key in third_checkpoint_key.json (no labels).
Usage: python -X utf8 select_third_checkpoints.py CHECKPOINTS_JSONL
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import questions, utc  # noqa: E402
from select_checkpoints_numeric import NUMERIC  # noqa: E402

DAY = 86400
cps = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
used = [json.loads(l) for f in ("checkpoint_rows.jsonl", "fresh_rows.jsonl") for l in open(HERE / f, encoding="utf-8")]
used_ids = {r["checkpoint_id"] for r in used}
used_t = defaultdict(list)
for r in used:
    used_t[r["event_key"]].append(utc(r["as_of_utc"]))
orig = {q["event_key"]: utc(q["crowd_observed_at_utc"]) for q in questions().values()}


def gap(a, b):
    return abs((a - b).total_seconds()) / DAY


cand = defaultdict(list)
for c in cps:
    k, t = c["event_key"], utc(c["as_of_utc"])
    if c["family"] == "us-midterms-2026" or any(s in c["input"].split("\n")[0] for s in NUMERIC):
        continue
    if c["checkpoint_id"] in used_ids or len(c["visible_entry_ids"]) < 5 or int(c["position"]) == int(c["of"]):
        continue
    if not 0.10 <= float(c["crowd_probability"]) <= 0.90:
        continue
    if any(gap(t, u) < 14 for u in used_t[k]) or (k in orig and gap(t, orig[k]) < 7):
        continue
    cand[k].append(c)
rng = random.Random(11)
rows = []
for k in sorted(cand):
    pool = sorted(cand[k], key=lambda c: int(c["position"]))
    rng.shuffle(pool)
    pick = []
    for c in pool:
        if len(pick) < 2 and all(gap(utc(c["as_of_utc"]), utc(p["as_of_utc"])) >= 14 for p in pick):
            pick.append(c)
    rows += pick
rng.shuffle(rows)
key = {}
with open(HERE / "third_rows.jsonl", "w", encoding="utf-8") as out:
    for i, r in enumerate(rows, 1):
        tid = f"t{i:03d}"
        key[tid] = {f: r[f] for f in ("checkpoint_id", "event_key", "split", "family", "domain")}
        out.write(json.dumps({"id": tid, "numeric": False, **{f: r[f] for f in (
            "checkpoint_id", "event_key", "family", "domain", "split", "position", "of", "as_of_utc", "crowd_probability",
            "crowd_observed_at_utc", "input")}}, ensure_ascii=False) + "\n")
(HERE / "third_checkpoint_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print(len(rows), "rows;", len({r["event_key"] for r in rows}), "events;", Counter(r["domain"] for r in rows),
      Counter(r["split"] for r in rows))
