"""Extra checks on the frozen checkpoint forecasts: a 'hard numbers where there are numbers, crowd elsewhere' rule
against the three-item mix, and which numeric events drive the gains.
Usage: python -X utf8 checkpoints/score_cp_extra.py  (reads checkpoints/results/cp_predictions.jsonl)"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parent / "results"
rows = [json.loads(l) for l in (R / "cp_predictions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
for r in rows:
    r["h_or_crowd"] = r["hard_numbers"] if r["hard_numbers"] is not None else r["crowd"]


def boot(d, groups, draws=10000, seed=0):
    g, inv = np.unique(groups, return_inverse=True)
    s, c = np.bincount(inv, weights=d), np.bincount(inv).astype(float)
    pick = np.random.default_rng(seed).integers(0, len(g), (draws, len(g)))
    st = s[pick].sum(1) / c[pick].sum(1)
    return d.mean(), np.percentile(st, [2.5, 97.5]), (st < 0).mean()


def cmp(name, sub, a, b):
    y = np.array([r["outcome"] for r in sub], float)
    d = (np.array([r[a] for r in sub]) - y) ** 2 - (np.array([r[b] for r in sub]) - y) ** 2
    m, ci, sh = boot(d, np.array([r["event_key"] for r in sub]))
    m2, ci2, sh2 = boot(d, np.array([r["family"] for r in sub]))
    print(f"  {name:<34} {a} vs {b}: n={len(sub)} d {m:+.4f} event [{ci[0]:+.4f},{ci[1]:+.4f}] {100*sh:.0f}% | family [{ci2[0]:+.4f},{ci2[1]:+.4f}] {100*sh2:.0f}%")


for name, sub in [("all", rows), ("new events (train)", [r for r in rows if r["split"] == "train"]),
                  ("250-question events", [r for r in rows if r["split"] != "train"]),
                  ("excluding us-midterms-2026", [r for r in rows if r["family"] != "us-midterms-2026"])]:
    print(f"=== {name}")
    for a, b in [("h_or_crowd", "crowd"), ("h_or_crowd", "combo_2_3_4")]:
        cmp(name, sub, a, b)

print("\n=== numeric events: Brier gain vs crowd per event (negative = better)")
ev = defaultdict(list)
for r in rows:
    if r["numeric"]:
        ev[r["event_key"]].append(r)
out = []
for k, rs in ev.items():
    y = np.array([r["outcome"] for r in rs], float)
    f = lambda m: float(((np.array([r[m] for r in rs]) - y) ** 2).mean())
    out.append((sum(((r["hard_numbers"] - r["outcome"]) ** 2 - (r["crowd"] - r["outcome"]) ** 2) for r in rs) / len(rows),
                rs[0]["family"], rs[0]["split"], len(rs), f("crowd"), f("hard_numbers"), f("combo_2_3_4")))
for c, fam, sp, n, bc, bh, bm in sorted(out):
    print(f"  {fam[:44]:<44} {sp:<10} n={n:<2} crowd {bc:.3f} hard {bh:.3f} mix {bm:.3f}")
num = [r for r in rows if r["numeric"]]
top = [k for k, _ in sorted(((k, sum((r["hard_numbers"] - r["outcome"]) ** 2 - (r["crowd"] - r["outcome"]) ** 2 for r in rs))
                              for k, rs in ev.items()), key=lambda x: x[1])[:3]]
print("\n=== numeric rows without the 3 events with the largest hard-number gain")
cmp("numeric minus top 3 events", [r for r in num if r["event_key"] not in top], "hard_numbers", "crowd")
cmp("numeric minus top 3 events", [r for r in num if r["event_key"] not in top], "combo_2_3_4", "crowd")
cmp("numeric minus top 3 events", [r for r in num if r["event_key"] not in top], "hard_numbers", "combo_2_3_4")
