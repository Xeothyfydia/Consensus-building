"""Descriptive checks on the sibling set, written after the primary score (not pre-registered):
does a plain shrink toward No (crowd x k) explain the gain, and does it hold without the 3 rows a forecaster said it
recognised? Usage: python -X utf8 checkpoints/score_sibling_extra.py OUT_TXT
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "zero_shot_background"))
from zs_metrics import boot  # noqa: E402

R = {r["id"]: r for r in map(json.loads, (HERE / "sibling_rows.jsonl").read_text(encoding="utf-8").splitlines())}
lab = json.loads((HERE / "sibling_labels_DO_NOT_PROMPT.json").read_text(encoding="utf-8"))
F = {r["id"]: r for r in map(json.loads, (HERE / "forecasts" / "state_facts_sib.jsonl").read_text(encoding="utf-8").splitlines())}
ids = sorted(R)
y = np.array([lab[R[i]["event_key"]] for i in ids], float)
c = np.array([R[i]["crowd_probability"] for i in ids])
p = np.array([float(F[i]["probability"]) for i in ids])
cl = np.array([R[i]["parent_event"] for i in ids])
rec = np.array([bool(F[i].get("recognised_outcome")) for i in ids])
lines = [f"rows {len(ids)}; share resolved Yes {y.mean():.3f}; mean crowd {c.mean():.3f}; mean state facts {p.mean():.3f}"]


def rep(name, a, base, m=None):
    m = np.ones(len(ids), bool) if m is None else m
    d = (a - y) ** 2 - (base - y) ** 2
    b = boot(d[m], cl[m])
    lines.append(f"  {name:44s} n={m.sum():3d} d {d[m].mean():+.4f} CI [{b['ci95'][0]:+.4f},{b['ci95'][1]:+.4f}] {b['share_better']:.0%}")


for k in (0.9, 0.8, 0.7):
    rep(f"crowd x {k} vs crowd", c * k, c)
rep("state facts vs crowd x 0.8", p, c * 0.8)
rep("state facts vs crowd, excluding 3 recognised", p, c, ~rec)
up, dn = p > c + 0.005, p < c - 0.005
lines.append(f"  up moves toward outcome {int(y[up].sum())} of {up.sum()}; down moves toward outcome {int((y[dn] == 0).sum())} of {dn.sum()}")
print("\n".join(lines))
Path(sys.argv[1]).write_text("\n".join(lines) + "\n", encoding="utf-8")
