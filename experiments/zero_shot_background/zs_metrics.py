"""Shared scoring helpers (copied from score_followups.py) for score_mispricing.py."""
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA = REPO / "training_data" / "simple_forecasting_v1" / "verification"
FC = HERE / "forecasts"
DRAWS = 10000
CUTOFF = "2026-07-01"


def jl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def fit_platt(x, y, c=1.0):
    w = np.zeros(2)
    X = np.column_stack([x, np.ones_like(x)])
    reg = np.array([1.0 / c, 0.0])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ w))
        step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + np.diag(reg), X.T @ (p - y) + reg * w)
        w -= step
        if np.abs(step).max() < 1e-12:
            break
    return lambda q: 1 / (1 + np.exp(-(w[0] * logit(q) + w[1])))


def boot(values, fam, weighted=False, seed=0):
    """Family-clustered bootstrap of the mean of `values`. Returns point, 95% CI and P(mean < 0)."""
    fams, inv = np.unique(fam, return_inverse=True)
    sums = np.bincount(inv, weights=values, minlength=len(fams))
    cnts = np.bincount(inv, minlength=len(fams)).astype(float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(fams), (DRAWS, len(fams)))
    if weighted:
        stats = (sums / cnts)[pick].mean(axis=1)
        point = (sums / cnts).mean()
    else:
        stats = sums[pick].sum(axis=1) / cnts[pick].sum(axis=1)
        point = values.mean()
    lo, hi = np.percentile(stats, [2.5, 97.5])
    return {"diff": float(point), "ci95": [float(lo), float(hi)], "share_better": float((stats < 0).mean())}


def sq(p, y):
    return (np.asarray(p, float) - y) ** 2


def group_mean(values, groups):
    g, inv = np.unique(groups, return_inverse=True)
    return float((np.bincount(inv, weights=values) / np.bincount(inv)).mean())


def centred_skill(p, c, y, fam):
    lean = logit(p) - logit(c)
    med = np.median(lean)
    m = lean != med
    up = lean > med
    corr = np.where(up, y == 1, y == 0).astype(float)
    impl = np.where(up, c, 1 - c)
    if not m.any():
        return None
    b = boot((corr - impl)[m], fam[m])
    return {"accuracy": float(corr[m].mean()), "crowd_implied": float(impl[m].mean()), "skill": b["diff"],
            "ci95": b["ci95"], "questions": int(m.sum())}


def table(name, rows, models, comparisons, extra_groups=()):
    """rows: list of dicts with outcome, family, domain, and one probability per model."""
    out = {}
    slices = {"overall": rows, "political": [r for r in rows if r["domain"] == "political"],
              "nonpolitical": [r for r in rows if r["domain"] == "nonpolitical"]}
    for sname, s in slices.items():
        if not s:
            continue
        y = np.array([r["outcome"] for r in s], float)
        fam = np.array([r["family"] for r in s])
        res = {"n": [len(s), len(set(fam))], "brier": {m: float(sq([r[m] for r in s], y).mean()) for m in models}}
        res["vs"] = {f"{a}-{b}": boot(sq([r[a] for r in s], y) - sq([r[b] for r in s], y), fam) for a, b in comparisons}
        res["centred_direction"] = {m: centred_skill(np.array([r[m] for r in s]), np.array([r["crowd"] for r in s]), y, fam)
                                    for m in models if m not in ("crowd", "platt")}
        res["mean_abs_shift"] = {m: float(np.mean([abs(r[m] - r["crowd"]) for r in s])) for m in models}
        out[sname] = res
    y = np.array([r["outcome"] for r in rows], float)
    fam = np.array([r["family"] for r in rows])
    out["family_weighted"] = {"brier": {m: group_mean(sq([r[m] for r in rows], y), fam) for m in models},
                              "vs": {f"{a}-{b}": boot(sq([r[a] for r in rows], y) - sq([r[b] for r in rows], y), fam, True)
                                     for a, b in comparisons}}
    for g in extra_groups:
        out[f"{g}_weighted"] = {"brier": {m: group_mean(sq([r[m] for r in rows], y), np.array([r[g] for r in rows]))
                                          for m in models}}
    print(f"\n=== {name}: {len(rows)} rows, {len(set(fam))} families")
    print(f"{'slice':<18}{'n':>9}" + "".join(f"{m:>15}" for m in models))
    for sname, res in out.items():
        n = res.get("n")
        print(f"{sname:<18}{(f'{n[0]}/{n[1]}' if n else ''):>9}" + "".join(f"{res['brier'][m]:>15.5f}" for m in models))
    for sname in ("overall", "political", "nonpolitical", "family_weighted"):
        if sname in out:
            print(f"  {sname:<16}" + " | ".join(f"{k}: {v['diff']:+.4f} [{v['ci95'][0]:+.4f},{v['ci95'][1]:+.4f}] {100 * v['share_better']:.0f}%"
                                                for k, v in out[sname]["vs"].items()))
    for m, d in out["overall"]["centred_direction"].items():
        if d:
            print(f"  centred {m:<14} acc {d['accuracy']:.3f} vs {d['crowd_implied']:.3f} skill {d['skill']:+.3f} "
                  f"CI [{d['ci95'][0]:+.3f},{d['ci95'][1]:+.3f}]; mean|shift| {out['overall']['mean_abs_shift'][m]:.4f}")
    return out


def topic_group(f):
    """Families that track the same underlying story (e.g. weekly AAA diesel and gasoline prices, the Iran
    families) are grouped, so a later-dated row's text can leak into an earlier row read in the same batch."""
    g = re.sub(r'(-week-ending)?-\d{4}(-\d{2}){0,2}$', '', f)
    g = re.sub(r'-(nov|oct|sep|aug|jul|jun|may)-\d+(-\d+)?$', '', g)
    if g.startswith('us-aaa-national'):
        return 'us-aaa-fuel'
    return 'iran' if 'iran' in g else g


def mark_exposed(rows, batch_of, date_field):
    """exposed = another row in the same forecaster batch, same topic group, dated later."""
    for r in rows:
        r["exposed"] = any(o is not r and batch_of(o) == batch_of(r) and topic_group(o["family"]) == topic_group(r["family"])
                           and o[date_field][:10] > r[date_field][:10] for o in rows)


