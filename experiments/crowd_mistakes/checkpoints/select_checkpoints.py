"""Pick the checkpoint rows for the combination check.

Source: training_data/multi_checkpoint_v1/full/checkpoints.jsonl on branch claude/project-thread-2noj61 (commit 4037e6c),
passed as CHECKPOINTS_JSONL. An event is usable when at least 3 of its checkpoints show 5 or more timeline entries.
- One checkpoint per usable event, drawn at random (seed 7) among its checkpoints with 5+ entries. For validation/test
  events (the same questions as the 250-question tests) the draw avoids checkpoints within 7 days of the original cutoff.
- Every checkpoint (5+ entries or not) of the numeric events listed in NUMERIC, so hard numbers can be tested.
Each row gets an opaque id k001... in random order; the id -> checkpoint key is in checkpoint_key.json (no labels).
Usage: python -X utf8 select_checkpoints.py CHECKPOINTS_JSONL
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import ZS, jl, questions, utc  # noqa: E402

NUMERIC = ["real GDP** increase by more than 3.0%", "CPI rise more than 0.3% in October 2026",
           "Reddit Inc. report Above 134 million", "Spotify Technology S.A. report Above 790 million",
           "Uber Technologies Inc. report Above 4.1 billion", "Discharge Petition No. 27",
           "Crude Oil (CL) settle at >$84 in June", "Silver (SI) hit (LOW) $60", "average **gas prices** be above $4.00",
           "Fed increase interest rates by 25 bps after the July 2026", "Fed increase interest rates by 25 bps after the June 2026",
           "Fed increase interest rates by 25 bps after the September 2026", "FAIR Plan policies in force",
           "John Cornyn win the Texas Republican Senate Primary runoff by 9%", "margin of victory for Republicans in the governor election in Texas",
           "number of ICE removals be above 450000", "voter turnout be between 53% and 56%"]

cps = jl(sys.argv[1])
ev = defaultdict(list)
for c in cps:
    ev[c["event_key"]].append(c)
orig = {q["event_key"]: utc(q["crowd_observed_at_utc"]) for q in questions().values()}
rng = random.Random(7)
rows, numeric_events = [], set()
for k in sorted(ev):
    v = sorted(ev[k], key=lambda c: c["position"])
    if sum(len(c["visible_entry_ids"]) >= 5 for c in v) < 3:
        continue
    head = v[0]["input"].split("\n")[0]
    is_num = any(s in head for s in NUMERIC)
    if is_num:
        numeric_events.add(k)
        pick = v
    else:
        ok = [c for c in v if len(c["visible_entry_ids"]) >= 5]
        if k in orig:
            far = [c for c in ok if abs((utc(c["as_of_utc"]) - orig[k]).total_seconds()) >= 7 * 86400]
            ok = far or ok
        pick = [rng.choice(ok)]
    for c in pick:
        rows.append(dict(c, numeric=is_num))
assert len(numeric_events) == len(NUMERIC), (len(numeric_events), len(NUMERIC))
rng.shuffle(rows)
key = {}
with open(HERE / "checkpoint_rows.jsonl", "w", encoding="utf-8") as out:
    for i, r in enumerate(rows, 1):
        kid = f"k{i:03d}"
        key[kid] = {"checkpoint_id": r["checkpoint_id"], "event_key": r["event_key"], "split": r["split"],
                    "family": r["family"], "domain": r["domain"], "numeric": r["numeric"]}
        out.write(json.dumps({"id": kid, **{f: r[f] for f in ("checkpoint_id", "event_key", "family", "domain", "split",
                  "position", "of", "as_of_utc", "crowd_probability", "crowd_observed_at_utc", "numeric", "input")}},
                             ensure_ascii=False) + "\n")
(HERE / "checkpoint_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
from collections import Counter
print(len(rows), "rows;", Counter((r["split"], r["numeric"]) for r in rows))
