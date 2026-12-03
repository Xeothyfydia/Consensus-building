"""Pick fresh rows to retest state facts outside the US midterms.

Pre-registered before any fact gathering (Dec 3 2026):
- Rows: for each of the 142 non-midterm, non-numeric events in checkpoint_rows.jsonl, one other checkpoint with 5+ timeline
  entries at least 14 days from the checkpoint already used (and, for validation/test events, at least 7 days from the
  original 250-question cutoff), drawn at random (seed 11). Plus one checkpoint (5+ entries, seed 11) from each
  non-midterm, non-numeric event of the dataset that was never used.
- Primary test: state facts vs crowd on all fresh rows, Brier, 95% interval clustered by event and by family.
- Secondary: the political rows alone; and the composite rule over the 349 + fresh rows is NOT a test (it reuses rows).
- The gain counts as holding up if the primary difference is below zero with the event-clustered interval excluding zero.
Ids are f001... in random order; the id -> checkpoint key is in fresh_checkpoint_key.json (no labels).
Usage: python -X utf8 select_fresh_checkpoints.py CHECKPOINTS_JSONL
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

cps = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
used = [json.loads(l) for l in open(HERE / "checkpoint_rows.jsonl", encoding="utf-8")]
used_ev = {r["event_key"]: r for r in used}
rest = sorted(r["event_key"] for r in used if r["family"] != "us-midterms-2026" and not r["numeric"])
ev = defaultdict(list)
for c in cps:
    ev[c["event_key"]].append(c)
orig = {q["event_key"]: utc(q["crowd_observed_at_utc"]) for q in questions().values()}
DAY = 86400
rng = random.Random(11)
rows = []


def far_from_orig(k, c):
    return k not in orig or abs((utc(c["as_of_utc"]) - orig[k]).total_seconds()) >= 7 * DAY


for k in rest:
    u = utc(used_ev[k]["as_of_utc"])
    ok = [c for c in sorted(ev[k], key=lambda c: c["position"]) if len(c["visible_entry_ids"]) >= 5
          and abs((utc(c["as_of_utc"]) - u).total_seconds()) >= 14 * DAY and far_from_orig(k, c)]
    if ok:
        rows.append(dict(rng.choice(ok), origin="new date"))
for k in sorted(ev):
    if k in used_ev:
        continue
    v = sorted(ev[k], key=lambda c: c["position"])
    if v[0]["family"] == "us-midterms-2026" or any(s in v[0]["input"].split("\n")[0] for s in NUMERIC):
        continue
    ok = [c for c in v if len(c["visible_entry_ids"]) >= 5 and far_from_orig(k, c)]
    if ok:
        rows.append(dict(rng.choice(ok), origin="new event"))
rng.shuffle(rows)
key = {}
with open(HERE / "fresh_rows.jsonl", "w", encoding="utf-8") as out:
    for i, r in enumerate(rows, 1):
        fid = f"f{i:03d}"
        key[fid] = {f: r[f] for f in ("checkpoint_id", "event_key", "split", "family", "domain", "origin")}
        out.write(json.dumps({"id": fid, "numeric": False, **{f: r[f] for f in (
            "checkpoint_id", "event_key", "family", "domain", "split", "position", "of", "as_of_utc", "crowd_probability",
            "crowd_observed_at_utc", "input")}}, ensure_ascii=False) + "\n")
(HERE / "fresh_checkpoint_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print(len(rows), "rows;", Counter((r["origin"], r["domain"]) for r in rows), Counter(r["split"] for r in rows))
