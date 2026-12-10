"""Run with the expanded training_data directory as argument; writes validation.csv."""
import csv
import gzip
import json
import sys
from collections import defaultdict
from math import comb
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
data = Path(sys.argv[1])
multi = data / "multi_checkpoint_v1"
categories = json.loads((multi / "family_categories.json").read_text())["families"]
quality = here.parent / "teacher_cpu_preflight/training_quality"
excluded = set(json.loads((quality / "verification.json").read_text())["train_ids_to_exclude_for_strict_family_holdout"])
with gzip.open(quality / "train.jsonl.gz", "rt") as stream:
    training = [r for r in map(json.loads, stream) if r["checkpoint_id"] not in excluded]
families = {r["family"] for r in training}
events = {r["event_key"] for r in training}
rules = {"central_banks": "sharpen", "geopolitics": "sharpen",
         "companies_tech": "soften", "culture_awards": "soften", "elections": "soften",
         "government_politics": "soften", "markets_commodities": "soften"}
with (here.parent / "prophethacks_validation/predictions.jsonl").open() as stream:
    validation = list(map(json.loads, stream))
assert len({r["id"] for r in validation}) == len(validation) == 499
rows = [r for r in validation if categories[r["family"]] in rules and r["family"] not in families and r["event"] not in events]
keys = {r["event"] for r in rows}
labels = {r["event_key"]: r["label"] for r in json.loads((data / "simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json").read_text()) if r["event_key"] in keys}
for source in ("expansion", "validation_extension"):
    for key, value in json.loads((multi / f"{source}_labels_DO_NOT_PROMPT.json").read_text()).items():
        if key in keys:
            labels[key] = float(value["outcome_prices"][value["outcomes"].index("Yes")])
assert set(labels) == keys and set(labels.values()) <= {0, 1}
groups = defaultdict(lambda: defaultdict(list))
for r in rows:
    category = categories[r["family"]]
    p = r["crowd"]
    q = (np.clip(p + .02*np.sign(p-.5), 0, 1) if rules[category] == "sharpen"
         else p - np.sign(p-.5)*min(.02, abs(p-.5)))
    y = labels[r["event"]]
    groups[category][r["family"]].append((p-y)**2 - (q-y)**2)

with (here / "validation.csv").open("w") as stream:
    writer = csv.writer(stream)
    writer.writerow("category,rule,checkpoints,families,winning_families,checkpoint_gain,family_gain,bootstrap_low95,bootstrap_high95,min_leave_one_family_gain,one_sided_family_sign_p".split(","))
    for category in sorted(rules):
        values = list(groups[category].values())
        if not values:
            writer.writerow([category, rules[category], 0, 0] + [""]*7)
            continue
        means = np.array([np.mean(v) for v in values])
        n = len(means)
        draws = np.random.default_rng(42).integers(n, size=(10000, n))
        wins = int(sum(means > 0))
        trials = int(sum(means != 0))
        sign_p = sum(comb(trials, k) for k in range(wins, trials+1))/2**trials
        low, high = np.quantile(means[draws].mean(axis=1), [.025, .975])
        loo = (means.sum()-means.max())/(n-1) if n > 1 else np.nan
        writer.writerow([category, rules[category], sum(map(len, values)), n, wins, *[round(v, 6) for v in (np.concatenate(values).mean(), means.mean(), low, high, loo, sign_p)]])
