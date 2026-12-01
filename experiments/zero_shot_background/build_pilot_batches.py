"""Test 2: blinded batches for the multi-checkpoint pilot (30 train events, 146 checkpoints).

Arms
  timeline     the pilot prompt as built by build_multi_checkpoint_pilot.py (question, rules, dated Wikipedia
               timeline entries public at least 24 h before the checkpoint, crowd price at the checkpoint)
  no_timeline  the same question, rules, checkpoint date and crowd price, without the timeline
  recall       one row per event (question and rules only), for the leakage check

Batches are grouped by checkpoint position (batch k holds the k-th checkpoint of every event), so a
forecaster never sees a later checkpoint of the same event, whose timeline or price would reveal what
happened after an earlier one. Ids are opaque (c001...) and shuffled within each batch.

Usage: python -X utf8 build_pilot_batches.py PILOT_CHECKPOINTS_JSONL OUT_DIR
"""
import json
import random
import sys
from pathlib import Path

SEED = 20261201
cps = [json.loads(x) for x in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if x.strip()]
out = Path(sys.argv[2])
rng = random.Random(SEED)

by_pos = {}
for c in cps:
    by_pos.setdefault(int(c["position"]), []).append(c)
key, n = {}, 0
arms = {"timeline": {}, "no_timeline": {}}
for pos in sorted(by_pos):
    group = by_pos[pos][:]
    rng.shuffle(group)
    for c in group:
        n += 1
        cid = f"c{n:03d}"
        key[cid] = {k: c[k] for k in ("checkpoint_id", "event_key", "family", "domain", "split", "position", "of",
                                      "as_of_utc", "crowd_probability", "crowd_observed_at_utc")}
        key[cid]["timeline_entries"] = len(c["visible_entry_ids"])
        prompt = c["input"]
        head, _, rest = prompt.partition("\n\nTimeline (oldest first):")
        crowd_line = rest.rsplit("\n\n", 1)[-1]
        assert crowd_line.startswith("As of "), crowd_line
        base = {"id": cid, "checkpoint_date_utc": c["as_of_utc"][:10], "crowd_probability_yes": float(c["crowd_probability"])}
        arms["timeline"].setdefault(pos, []).append(dict(base, prompt=prompt))
        arms["no_timeline"].setdefault(pos, []).append(dict(base, prompt=head + "\n\n" + crowd_line))

for arm, groups in arms.items():
    d = out / arm
    d.mkdir(parents=True, exist_ok=True)
    for pos, items in groups.items():
        (d / f"position_{pos}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items),
                                                 encoding="utf-8")

events = {}
for c in cps:
    if c["event_key"] not in events:
        q = c["input"].split("\n\nTimeline (oldest first):")[0]
        events[c["event_key"]] = q
recall = []
for i, (ek, q) in enumerate(sorted(events.items()), 1):
    rid = f"e{i:02d}"
    recall.append({"id": rid, "text": q})
    key[rid] = {"event_key": ek}
(out / "recall").mkdir(exist_ok=True)
(out / "recall" / "events.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in recall),
                                             encoding="utf-8")
(out / "pilot_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print({"checkpoints": n, "events": len(events), "by_position": {p: len(v) for p, v in by_pos.items()}})
