"""Compare the frozen rule on separate validation families. Pass expanded training_data path."""
import gzip
import json
import sys
from pathlib import Path
from statistics import mean

here = Path(__file__).resolve().parent
data = Path(sys.argv[1])
multi = data / "multi_checkpoint_v1"
categories = json.loads((multi / "family_categories.json").read_text())["families"]
quality = here.parent / "teacher_cpu_preflight/training_quality"
excluded = set(json.loads((quality / "verification.json").read_text())["train_ids_to_exclude_for_strict_family_holdout"])
with gzip.open(quality / "train.jsonl.gz", "rt") as stream:
    training = [r for r in map(json.loads, stream) if r["checkpoint_id"] not in excluded and categories.get(r["family"]) == "macro_data"]
cutoff = max(r["as_of_utc"] for r in training)
families = {r["family"] for r in training}
with (multi / "full/checkpoints.jsonl").open() as stream:
    validation = [r for r in map(json.loads, stream) if r["split"] == "validation" and categories.get(r["family"]) == "macro_data" and r["family"] not in families]
later = [r for r in validation if min(r["as_of_utc"], r["crowd_observed_at_utc"]) > cutoff]
keys = {r["event_key"] for r in validation}
labels = {r["event_key"]: r["label"] for r in json.loads((data / "simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json").read_text()) if r["event_key"] in keys}
for name in ("expansion", "validation_extension"):
    for key, value in json.loads((multi / f"{name}_labels_DO_NOT_PROMPT.json").read_text()).items():
        if key in keys:
            labels[key] = float(value["outcome_prices"][value["outcomes"].index("Yes")])
assert keys == set(labels) and set(labels.values()) <= {0, 1}
print("Latest training checkpoint", cutoff)
for group, rows in [("later quotes", later), ("all separate validation families", validation)]:
    by_family = {}
    for r in rows:
        p = r["crowd_probability"]
        q = max(p-.02, min(.5, p+.02))
        y = labels[r["event_key"]]
        by_family.setdefault(r["family"], []).append(((p-y)**2, (q-y)**2))
        if group == "later quotes":
            print(r["checkpoint_id"], r["family"], p, q, y)
    losses = [pair for pairs in by_family.values() for pair in pairs]
    print(group, len(rows), len(by_family))
    for i in (0, 1):
        print("crowd" if i == 0 else "adjusted", "checkpoint", mean(v[i] for v in losses), "family", mean(mean(v[i] for v in pairs) for pairs in by_family.values()))
