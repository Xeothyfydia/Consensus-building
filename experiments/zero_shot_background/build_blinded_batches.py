"""Build blinded forecasting batches for the zero-shot background test.

Reads validation.jsonl and test.jsonl, drops every outcome field, shuffles the
250 questions together under opaque ids (z001..z250) so forecasters cannot tell
the splits apart, and writes three arms:

  with_background/  question, resolution criteria, background text, dates, crowd
  no_background/    the same minus the background text (event_details)
  recall/           question and resolution criteria only, for the leakage check

The key that maps opaque ids back to event keys is written to key.json and is
never shown to a forecaster. Labels are not read or written here.

Usage: python -X utf8 experiments/zero_shot_background/build_blinded_batches.py OUT_DIR
"""
import json
import random
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "training_data" / "simple_forecasting_v1" / "verification"
BATCH = 50
SEED = 20261201

out = Path(sys.argv[1])
rows = []
for split in ("validation", "test"):
    for line in (DATA / f"{split}.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        rows.append({"split": split, "event_key": r["event_key"], "family": r["family"], "input": r["input"]})
random.Random(SEED).shuffle(rows)

key = {}
arms = {"with_background": [], "no_background": [], "recall": []}
for i, r in enumerate(rows, 1):
    qid = f"z{i:03d}"
    e = r["input"]
    key[qid] = {"split": r["split"], "event_key": r["event_key"], "family": r["family"]}
    common = {
        "id": qid,
        "question": e["question"],
        "resolution_criteria": e["resolution_criteria"],
    }
    crowd = {
        "forecast_as_of_utc": e["forecast_as_of_utc"],
        "crowd_probability_yes": e["crowd_probability"],
        "crowd_observed_at_utc": e["crowd_observed_at_utc"],
        "crowd_source": e["crowd_source"],
        "crowd_probability_kind": e["crowd_probability_kind"],
    }
    arms["with_background"].append({**common, "background": e["event_details"], **crowd})
    arms["no_background"].append({**common, **crowd})
    arms["recall"].append(common)

for arm, items in arms.items():
    d = out / arm
    d.mkdir(parents=True, exist_ok=True)
    size = 125 if arm == "recall" else BATCH
    for b in range(0, len(items), size):
        path = d / f"batch_{b // size + 1:02d}.jsonl"
        path.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items[b:b + size]), encoding="utf-8")
(out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
print({arm: len(items) for arm, items in arms.items()})
