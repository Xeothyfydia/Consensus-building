"""Run with the expanded training_data directory as the sole argument."""
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
quality = here.parent / "teacher_cpu_preflight/training_quality"
data = Path(sys.argv[1])
multi = data / "multi_checkpoint_v1"
categories = json.loads((multi / "family_categories.json").read_text())["families"]
excluded = set(json.loads((quality / "verification.json").read_text())["train_ids_to_exclude_for_strict_family_holdout"])
with gzip.open(quality / "train.jsonl.gz", "rt") as stream:
    rows = [r for r in map(json.loads, stream) if r["checkpoint_id"] not in excluded]
events = {r["event_key"] for r in rows}
labels = {r["event_key"]: r["label"] for r in json.loads((data / "simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json").read_text()) if r["event_key"] in events}
for source in ("expansion", "validation_extension"):
    for key, value in json.loads((multi / f"{source}_labels_DO_NOT_PROMPT.json").read_text()).items():
        if key in events:
            labels[key] = float(value["outcome_prices"][value["outcomes"].index("Yes")])
assert len({r["checkpoint_id"] for r in rows}) == len(rows) == 2061
assert set(labels) == events and set(labels.values()) <= {0, 1}

groups = defaultdict(lambda: defaultdict(list))
for r in rows:
    p = r["crowd_probability"]
    confidence = max(p, 1-p)
    band = "50–70%" if confidence < .7 else "70–90%" if confidence < .9 else "90–100%"
    family = r["family"]
    category = categories.get(family, "unmapped")
    direction = np.sign(p - .5)
    y = labels[r["event_key"]]
    sharpen = np.clip(p + .02 * direction, 0, 1)
    soften = p - direction * min(.02, abs(p - .5))
    gains = [(p-y)**2 - (q-y)**2 for q in (sharpen, soften)]
    for group in [(category, "all"), (category, band)]:
        groups[group][family].append(gains)

with (here / "screen.csv").open("w") as file:
    writer = csv.writer(file)
    writer.writerow("category,confidence,checkpoints,families,adjustment,checkpoint_gain,family_gain,family_low95,family_high95".split(","))
    for (category, band), families in sorted(groups.items()):
        values = list(families.values())
        means = np.array([np.mean(v, axis=0) for v in values])
        draws = np.random.default_rng(42).integers(len(values), size=(10000, len(values)))
        limits = np.quantile(means[draws].mean(axis=1), [.025, .975], axis=0)
        pooled = np.concatenate(values)
        for i, name in enumerate(["sharpen", "soften"]):
            writer.writerow([category, band, len(pooled), len(values), name, *[round(x, 6) for x in (pooled.mean(axis=0)[i], means.mean(axis=0)[i], *limits[:, i])]])
