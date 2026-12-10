"""Score the frozen historical checkpoint file with whole-meeting resampling."""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np

groups = defaultdict(list)
for r in csv.DictReader(Path(__file__).with_name("fed_archive.csv").open()):
    y = int(r["yes"])
    groups[r["meeting"]].append([(float(r[k])-y)**2 for k in ("crowd", "adjusted")])
means = np.array([np.mean(v, axis=0) for v in groups.values()])
sizes = np.array([len(v) for v in groups.values()])
draws = np.random.default_rng(42).integers(len(groups), size=(10000, len(groups)))
gains = means[:, 0]-means[:, 1]
for name, weights in [("checkpoint", sizes), ("family", np.ones(len(groups)))]:
    brier = np.average(means, axis=0, weights=weights)
    bootstrap = (gains*weights)[draws].sum(axis=1)/weights[draws].sum(axis=1)
    print(name, *brier, brier[0]-brier[1], np.quantile(bootstrap,[.025,.975]))
print("meetings/checkpoints/wins",len(groups),sum(sizes),sum(gains>0))
for k, v in zip(groups, gains):
    print(k, round(v, 6))
