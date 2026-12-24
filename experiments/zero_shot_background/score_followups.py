"""Score the two follow-up tests once their forecasts are frozen.

Test 1 (long background): the 250 validation/test questions with a ~2,000-token background built from the
full text of their own pre-forecast sources (forecasts/long_background.jsonl), compared with the frozen
first-round arms (short ~80-token background, no background), the crowd and the Platt-scaled crowd.

Test 2 (multi-checkpoint pilot): 146 checkpoints of 30 train events, with and without the dated Wikipedia
timeline (forecasts/pilot_timeline.jsonl, forecasts/pilot_no_timeline.jsonl), compared with the crowd price at
each checkpoint and a Platt-scaled crowd fitted on train events outside the pilot families.

Bootstraps resample whole families (10,000 draws). Usage: python -X utf8 score_followups.py
"""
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


results = {}

# ---------------- Test 1: long background ----------------
first = {r["id"]: r for r in jl(HERE / "results" / "predictions.jsonl")}
long_fc = {r["id"]: r for r in jl(FC / "long_background.jsonl")}
assert set(long_fc) == set(first)
stats = json.loads((FC / "long_background_stats.json").read_text(encoding="utf-8"))
rows1 = []
for qid, r in sorted(first.items()):
    rows1.append(dict(r, long_background=float(long_fc[qid]["probability"]),
                      recognised_long=bool(long_fc[qid].get("recognised_outcome")),
                      background_tokens=stats[qid]["background_tokens"]))
order = sorted(r["id"] for r in rows1)
mark_exposed(rows1, lambda r: order.index(r["id"]) // 50, "forecast_as_of_utc")
m1 = ("crowd", "platt", "no_background", "with_background", "long_background")
c1 = (("long_background", "crowd"), ("long_background", "with_background"), ("long_background", "no_background"),
      ("long_background", "platt"))
results["test1"] = {"exposed_rows": {sp: sum(r["exposed"] for r in rows1 if r["split"] == sp) for sp in ("validation", "test")}}
for split in ("test", "validation", "combined"):
    s = rows1 if split == "combined" else [r for r in rows1 if r["split"] == split]
    results["test1"][split] = table(f"Test 1 long background / {split}", s, m1, c1)
    results["test1"][split + "_clean"] = table(f"Test 1 long background / {split}, unexposed rows only",
                                               [r for r in s if not r["exposed"]], m1, c1)
s = [r for r in rows1 if r["forecast_as_of_utc"][:10] >= CUTOFF and not r["exposed"]]
results["test1"]["combined_after_cutoff"] = table("Test 1 / combined clean, forecast after 2026-07-01", s, m1, c1)
s = [r for r in rows1 if r["background_tokens"] >= 1500 and not r["exposed"]]
results["test1"]["combined_bg_1500plus"] = table("Test 1 / combined clean, long background >= 1500 tokens", s, m1, c1)
results["test1"]["recognised_long"] = sum(r["recognised_long"] for r in rows1)

# ---------------- Test 2: multi-checkpoint pilot ----------------
key = json.loads((FC / "pilot_key.json").read_text(encoding="utf-8"))
tl = {r["id"]: r for r in jl(FC / "pilot_timeline.jsonl")}
nt = {r["id"]: r for r in jl(FC / "pilot_no_timeline.jsonl")}
rc = {r["id"]: r for r in jl(FC / "pilot_recall.jsonl")}
labels = {}
train = jl(DATA / "train.jsonl")
for r in train:
    labels[r["event_key"]] = int(r["label"])
pilot_families = {k["family"] for k in key.values() if "family" in k}
platt_rows = [r for r in train if r["family"] not in pilot_families]
platt = fit_platt(logit([r["crowd_probability"] for r in platt_rows]), np.array([r["label"] for r in platt_rows], float))
recall_by_event = {key[i]["event_key"]: r for i, r in rc.items()}
rows2 = []
for cid, k in sorted(key.items()):
    if not cid.startswith("c"):
        continue
    c = float(k["crowd_probability"])
    rec = recall_by_event[k["event_key"]]
    rows2.append({"id": cid, "checkpoint_id": k["checkpoint_id"], "event_key": k["event_key"], "family": k["family"],
                  "domain": k["domain"], "position": int(k["position"]), "as_of_utc": k["as_of_utc"],
                  "timeline_entries": k["timeline_entries"], "outcome": labels[k["event_key"]], "crowd": c,
                  "platt": float(platt(c)), "timeline": float(tl[cid]["probability"]),
                  "no_timeline": float(nt[cid]["probability"]),
                  "recognised": bool(tl[cid].get("recognised_outcome") or nt[cid].get("recognised_outcome")),
                  "recall": rec["recall"], "recalled_outcome": rec.get("recalled_outcome")})
mark_exposed(rows2, lambda r: r["position"], "as_of_utc")
results_exposed_pilot = sum(r["exposed"] for r in rows2)
m2 = ("crowd", "platt", "no_timeline", "timeline")
c2 = (("timeline", "crowd"), ("timeline", "no_timeline"), ("no_timeline", "crowd"), ("timeline", "platt"))
results["test2"] = {"platt_fitted_on": len(platt_rows), "exposed_checkpoints": results_exposed_pilot}
results["test2"]["clean"] = table("Test 2 pilot / unexposed checkpoints", [r for r in rows2 if not r["exposed"]], m2, c2,
                                  extra_groups=("event_key",))
results["test2"]["all"] = table("Test 2 pilot / all checkpoints", rows2, m2, c2, extra_groups=("event_key",))
results["test2"]["5plus_entries"] = table("Test 2 pilot / checkpoints with >= 5 timeline entries",
                                          [r for r in rows2 if r["timeline_entries"] >= 5], m2, c2, extra_groups=("event_key",))
results["test2"]["no_recall_flag"] = table("Test 2 pilot / no recall or recognised flag",
                                           [r for r in rows2 if r["recall"] == "no" and not r["recognised"]], m2, c2,
                                           extra_groups=("event_key",))
by_pos = {}
print("\nTest 2 by checkpoint position (Brier):")
for pos in sorted({r["position"] for r in rows2}):
    s = [r for r in rows2 if r["position"] == pos]
    y = np.array([r["outcome"] for r in s], float)
    by_pos[pos] = {"n": len(s), **{m: float(sq([r[m] for r in s], y).mean()) for m in m2}}
    print(f"  position {pos}: n {len(s):>3} " + " ".join(f"{m} {by_pos[pos][m]:.5f}" for m in m2))
results["test2"]["by_position"] = by_pos
results["test2"]["leakage"] = {"recall": {v: sum(r["recall"] == v for r in rc.values()) for v in ("yes", "partial", "no")},
                               "recognised_checkpoints": sum(r["recognised"] for r in rows2),
                               "recalled": [{"event_key": r["event_key"], "recalled_outcome": r["recalled_outcome"],
                                             "outcome": r["outcome"]} for r in rows2 if r["recall"] == "yes" and r["position"] == 1]}
print("Test 2 leakage:", results["test2"]["leakage"])

(HERE / "results" / "followups_scores.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
with (HERE / "results" / "followups_predictions.jsonl").open("w", encoding="utf-8") as h:
    for r in rows1:
        h.write(json.dumps({"test": "long_background", **r}, ensure_ascii=False) + "\n")
    for r in rows2:
        h.write(json.dumps({"test": "pilot", **r}, ensure_ascii=False) + "\n")
