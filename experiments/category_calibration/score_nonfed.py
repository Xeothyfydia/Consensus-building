"""Bootstrap paired Brier gains by meeting within each reported slice."""
import csv
from pathlib import Path
from collections import defaultdict
import numpy as np

groups = defaultdict(lambda: defaultdict(list))
for r in csv.DictReader(Path(__file__).with_name("nonfed_archive.csv").open()):
    key = r["meeting"]
    bank = "ECB" if "ECB" in key else "BoE"
    period = {"23":"2023 tightening", "24":"2024 transition and easing", "25":"2025 post-cut pause"}[key.split("-")[1][:2]]
    losses = [(float(r[k])-int(r["yes"]))**2 for k in ("crowd", "adjusted")]
    for subset in ("Overall", bank, period):
        groups[subset][key].append(losses)
for subset, meetings in groups.items():
    means = np.array([np.mean(m, axis=0) for m in meetings.values()])
    counts = np.array([len(m) for m in meetings.values()])
    draws = np.random.default_rng(42).integers(len(means), size=(10000,len(means)))
    print(subset, sum(counts), len(meetings))
    for weights in (counts, np.ones(len(means))):
        score = np.average(means, axis=0, weights=weights)
        gains = means[:,0]-means[:,1]
        boot = (weights*gains)[draws].sum(axis=1)/weights[draws].sum(axis=1)
        print(*np.round([*score,score[0]-score[1],*np.quantile(boot,[.025,.975])],6))
