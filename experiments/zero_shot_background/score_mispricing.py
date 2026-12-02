"""Score test 3 (mispricing prompt) once its forecasts are frozen.

The mispricing arm reads the same ~2,000-token backgrounds as test 1 but is asked to list the key pieces of
information, judge whether the crowd under- or overweights each, and shift only for clear mis-weightings. Its
batches keep each topic group's dates apart, so every row is clean. Comparisons against the earlier arms use only
the rows that were clean in those arms.

Also reports a shift multiplier k fitted on validation (forecast log-odds = crowd log-odds + k * model lean) and
applied unchanged to test, for the mispricing and long-background arms.
Usage: python -X utf8 score_mispricing.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from zs_metrics import FC, boot, jl, logit, sq, table  # noqa: E402

prev = {r["id"]: r for r in jl(HERE / "results" / "followups_predictions.jsonl") if r["test"] == "long_background"}
mp = {r["id"]: r for r in jl(FC / "mispricing.jsonl")}
assert set(mp) == set(prev)
rows = []
for qid, r in sorted(prev.items()):
    m = mp[qid]
    pieces = m.get("pieces") or []
    rows.append(dict(r, mispricing=float(m["probability"]), recognised_mp=bool(m.get("recognised_outcome")),
                     n_under=sum(p.get("crowd_weighting") == "underweighted" for p in pieces),
                     n_over=sum(p.get("crowd_weighting") == "overweighted" for p in pieces),
                     n_pieces=len(pieces)))

models = ("crowd", "platt", "no_background", "long_background", "mispricing")
comps = (("mispricing", "crowd"), ("mispricing", "long_background"), ("mispricing", "no_background"),
         ("mispricing", "platt"))
results = {}
for split in ("test", "validation", "combined"):
    s = rows if split == "combined" else [r for r in rows if r["split"] == split]
    results[split + "_all_vs_crowd"] = table(f"Mispricing / {split}, all rows (earlier arms may be exposed)", s, models,
                                             (("mispricing", "crowd"), ("mispricing", "platt")))
    results[split + "_clean"] = table(f"Mispricing / {split}, rows clean in every arm", [r for r in s if not r["exposed"]],
                                      models, comps)


# ---- validation-fitted shift multiplier ----
def scaled(r, arm, k):
    lc = logit(r["crowd"])
    return float(1 / (1 + np.exp(-(lc + k * (logit(r[arm]) - lc)))))


grid = np.round(np.arange(0, 5.01, 0.05), 2)
mult = {}
for arm in ("mispricing", "long_background"):
    val = [r for r in rows if r["split"] == "validation" and (arm == "mispricing" or not r["exposed"])]
    yv = np.array([r["outcome"] for r in val], float)
    losses = [np.mean([(scaled(r, arm, k) - r["outcome"]) ** 2 for r in val]) for k in grid]
    k = float(grid[int(np.argmin(losses))])
    test = [r for r in rows if r["split"] == "test" and (arm == "mispricing" or not r["exposed"])]
    y = np.array([r["outcome"] for r in test], float)
    p = np.array([scaled(r, arm, k) for r in test])
    fam = np.array([r["family"] for r in test])
    c = np.array([r["crowd"] for r in test])
    pl = np.array([r["platt"] for r in test])
    mult[arm] = {"k": k, "val_rows": len(val), "val_brier_at_k": float(min(losses)),
                 "val_brier_k1": float(np.mean([(r[arm] - r["outcome"]) ** 2 for r in val])),
                 "test_rows": len(test), "test_brier_scaled": float(sq(p, y).mean()),
                 "test_brier_unscaled": float(sq([r[arm] for r in test], y).mean()),
                 "test_crowd": float(sq(c, y).mean()), "test_platt": float(sq(pl, y).mean()),
                 "scaled_minus_crowd": boot(sq(p, y) - sq(c, y), fam),
                 "scaled_minus_platt": boot(sq(p, y) - sq(pl, y), fam)}
    m = mult[arm]
    print(f"\nShift multiplier for {arm}: k={k} fitted on {len(val)} validation rows "
          f"(val Brier {m['val_brier_k1']:.5f} at k=1, {m['val_brier_at_k']:.5f} at k)")
    print(f"  test ({len(test)}): scaled {m['test_brier_scaled']:.5f}, unscaled {m['test_brier_unscaled']:.5f}, "
          f"crowd {m['test_crowd']:.5f}, Platt {m['test_platt']:.5f}")
    for name in ("scaled_minus_crowd", "scaled_minus_platt"):
        b = m[name]
        print(f"  {name}: {b['diff']:+.4f} [{b['ci95'][0]:+.4f},{b['ci95'][1]:+.4f}] better in {100 * b['share_better']:.0f}%")
results["shift_multiplier"] = mult

# ---- what the prompt produced ----
shift = np.array([r["mispricing"] - r["crowd"] for r in rows])
y = np.array([r["outcome"] for r in rows])
moved = np.abs(shift) >= 0.005
right = np.where(shift > 0, y == 1, y == 0)
impl = np.where(shift > 0, [r["crowd"] for r in rows], [1 - r["crowd"] for r in rows])
behaviour = {"kept_at_crowd": int((~moved).sum()), "moved_up": int((shift >= 0.005).sum()),
             "moved_down": int((shift <= -0.005).sum()), "mean_abs_shift": float(np.abs(shift).mean()),
             "big_moves_5pt": int((np.abs(shift) >= 0.05).sum()),
             "raw_direction_accuracy_moved": float(right[moved].mean()), "raw_crowd_implied_moved": float(impl[moved].mean()),
             "pieces_mean": float(np.mean([r["n_pieces"] for r in rows])),
             "share_pieces_underweighted": float(sum(r["n_under"] for r in rows) / max(1, sum(r["n_pieces"] for r in rows))),
             "share_pieces_overweighted": float(sum(r["n_over"] for r in rows) / max(1, sum(r["n_pieces"] for r in rows))),
             "recognised": sum(r["recognised_mp"] for r in rows)}
big = np.abs(shift) >= 0.05
if big.any():
    gain = sq([r["mispricing"] for r in rows], y) - sq([r["crowd"] for r in rows], y)
    behaviour["big_moves_helped"] = int((gain[big] < 0).sum())
    behaviour["big_moves_brier_gain_sum"] = float(gain[big].sum())
print("\nBehaviour:", json.dumps(behaviour, indent=1))
results["behaviour"] = behaviour

(HERE / "results" / "mispricing_scores.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
with (HERE / "results" / "mispricing_predictions.jsonl").open("w", encoding="utf-8") as h:
    for r in rows:
        h.write(json.dumps(r, ensure_ascii=False) + "\n")
