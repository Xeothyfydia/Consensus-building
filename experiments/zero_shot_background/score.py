"""Score the zero-shot background test once all forecasts are frozen.

Inputs (all produced before this script first ran):
  forecasts/with_background.jsonl, forecasts/no_background.jsonl, forecasts/recall.jsonl
  forecasts/key.json  (opaque id -> split, event_key, family)
Labels come from validation.jsonl / test.jsonl and are joined only here.

Reports, per split (validation, test) and slice (overall, political, nonpolitical, family-weighted):
  Brier of crowd, Platt-scaled crowd (fitted on train, sklearn-default L2 C=1), with-background,
  no-background; family-bootstrap 95% intervals for the Brier differences; raw and centred direction
  skill vs crowd-implied accuracy; and the same tables on leakage-filtered and date-filtered subsets.

Usage: python -X utf8 experiments/zero_shot_background/score.py
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA = REPO / "training_data" / "simple_forecasting_v1" / "verification"
FC = HERE / "forecasts"
CUTOFF = "2026-07-01"   # forecaster training data runs to about mid-2026
DRAWS = 10000


def jl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def fit_platt(x, y, c=1.0, iters=100):
    """Logistic regression on one feature, L2 penalty 1/(2C) on the slope only (matches sklearn lbfgs default)."""
    w = np.zeros(2)
    X = np.column_stack([x, np.ones_like(x)])
    reg = np.array([1.0 / c, 0.0])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + reg * w
        H = X.T @ (X * (p * (1 - p))[:, None]) + np.diag(reg)
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-12:
            break
    return w


# ---- load ---------------------------------------------------------------------------------------
key = json.loads((FC / "key.json").read_text(encoding="utf-8"))
wb = {r["id"]: r for r in jl(FC / "with_background.jsonl")}
nb = {r["id"]: r for r in jl(FC / "no_background.jsonl")}
rc = {r["id"]: r for r in jl(FC / "recall.jsonl")}
assert set(wb) == set(nb) == set(rc) == set(key), "forecast files do not cover every question"

labels, crowd, inputs = {}, {}, {}
for split in ("validation", "test"):
    for r in jl(DATA / f"{split}.jsonl"):
        labels[r["event_key"]] = int(r["label"])
        crowd[r["event_key"]] = float(r["crowd_probability"])
        inputs[r["event_key"]] = r["input"]
train = jl(DATA / "train.jsonl")
platt_w = fit_platt(logit([r["crowd_probability"] for r in train]), np.array([int(r["label"]) for r in train], float))

domains = json.loads((DATA / "test_family_domains.json").read_text(encoding="utf-8"))["families"]
domains.update(json.loads((HERE / "validation_family_domains.json").read_text(encoding="utf-8"))["families"])

rows = []
for qid, k in sorted(key.items()):
    ek = k["event_key"]
    c = crowd[ek]
    rec = rc[qid]
    rows.append({
        "id": qid, "split": k["split"], "event_key": ek, "family": k["family"], "domain": domains[k["family"]],
        "question": inputs[ek]["question"], "forecast_as_of_utc": inputs[ek]["forecast_as_of_utc"],
        "outcome": labels[ek], "crowd": c,
        "platt": float(1 / (1 + np.exp(-(platt_w[0] * logit(c) + platt_w[1])))),
        "with_background": float(wb[qid]["probability"]), "no_background": float(nb[qid]["probability"]),
        "recognised_with_bg": bool(wb[qid].get("recognised_outcome")),
        "recognised_no_bg": bool(nb[qid].get("recognised_outcome")),
        "recall": rec["recall"], "recalled_outcome": rec.get("recalled_outcome"),
        "recall_confidence": rec.get("recall_confidence"),
        "expected_resolution_date": rec.get("expected_resolution_date"),
    })
for r in rows:
    r["leak_flag"] = r["recall"] == "yes" or r["recognised_with_bg"] or r["recognised_no_bg"]
    r["recall_correct"] = (None if r["recalled_outcome"] not in ("Yes", "No")
                           else int(r["recalled_outcome"] == "Yes") == r["outcome"])

MODELS = ("crowd", "platt", "with_background", "no_background")


# ---- metrics ------------------------------------------------------------------------------------
def arr(sub, name):
    return np.array([r[name] for r in sub], float)


def brier(sub, name):
    return float(np.mean((arr(sub, name) - arr(sub, "outcome")) ** 2)) if sub else float("nan")


def fam_weighted(sub, name):
    fams = sorted({r["family"] for r in sub})
    return float(np.mean([brier([r for r in sub if r["family"] == f], name) for f in fams])) if fams else float("nan")


def bootstrap_diff(sub, a, b, weighted=False):
    """Family-clustered bootstrap of Brier(a) - Brier(b). Negative means a is better."""
    fams = sorted({r["family"] for r in sub})
    if not fams:
        return None
    rng = np.random.default_rng(0)
    per = []
    for f in fams:
        fr = [r for r in sub if r["family"] == f]
        d = (arr(fr, a) - arr(fr, "outcome")) ** 2 - (arr(fr, b) - arr(fr, "outcome")) ** 2
        per.append(d)
    stats = []
    for _ in range(DRAWS):
        pick = rng.integers(0, len(fams), len(fams))
        if weighted:
            stats.append(np.mean([per[i].mean() for i in pick]))
        else:
            stats.append(np.concatenate([per[i] for i in pick]).mean())
    stats = np.array(stats)
    point = np.mean([p.mean() for p in per]) if weighted else np.concatenate(per).mean()
    lo, hi = np.percentile(stats, [2.5, 97.5])
    return {"diff": float(point), "ci95": [float(lo), float(hi)], "share_a_better": float((stats < 0).mean())}


def skill_ci(correct, implied, fam):
    fams = np.unique(fam)
    if len(fams) == 0:
        return [float("nan")] * 2
    per = [correct[fam == f].astype(float) - implied[fam == f] for f in fams]
    rng = np.random.default_rng(0)
    stats = [np.concatenate([per[i] for i in rng.integers(0, len(fams), len(fams))]).mean() for _ in range(DRAWS)]
    return [float(x) for x in np.percentile(stats, [2.5, 97.5])]


def direction(sub, name):
    y, c, p = arr(sub, "outcome"), arr(sub, "crowd"), arr(sub, name)
    fam = np.array([r["family"] for r in sub])
    open_q = (c > 0) & (c < 1)
    lean = logit(p) - logit(c)
    out = {"questions": int(open_q.sum())}
    # Raw: only questions the forecaster actually moved (|shift| >= 0.005 in probability).
    moved = open_q & (np.abs(p - c) >= 0.005)
    up = lean > 0
    corr = np.where(up, y == 1, y == 0)
    impl = np.where(up, c, 1 - c)
    out["moved"] = int(moved.sum())
    out["moved_up"] = int((moved & up).sum())
    if moved.any():
        out["raw_accuracy"] = float(corr[moved].mean())
        out["raw_crowd_implied"] = float(impl[moved].mean())
        out["raw_skill"] = out["raw_accuracy"] - out["raw_crowd_implied"]
        out["raw_skill_ci95"] = skill_ci(corr[moved], impl[moved], fam[moved])
    # Centred: up if lean above the median lean, down if below; ties with the median are dropped.
    med = np.median(lean[open_q]) if open_q.any() else 0.0
    cen = open_q & (lean != med)
    cup = lean > med
    ccorr = np.where(cup, y == 1, y == 0)
    cimpl = np.where(cup, c, 1 - c)
    out["median_lean"] = float(med)
    out["centred_questions"] = int(cen.sum())
    if cen.any():
        out["centred_accuracy"] = float(ccorr[cen].mean())
        out["centred_crowd_implied"] = float(cimpl[cen].mean())
        out["centred_skill"] = out["centred_accuracy"] - out["centred_crowd_implied"]
        out["centred_skill_ci95"] = skill_ci(ccorr[cen], cimpl[cen], fam[cen])
    out["mean_abs_shift"] = float(np.abs(p - c)[open_q].mean())
    return out


def slices(sub):
    return {
        "overall": sub,
        "political": [r for r in sub if r["domain"] == "political"],
        "nonpolitical": [r for r in sub if r["domain"] == "nonpolitical"],
    }


def report(sub):
    res = {"questions": len(sub), "families": len({r["family"] for r in sub}), "brier": {}, "vs": {}, "direction": {}}
    for sname, s in slices(sub).items():
        res["brier"][sname] = {m: brier(s, m) for m in MODELS}
        res["brier"][sname]["n"] = [len(s), len({r["family"] for r in s})]
    res["brier"]["family_weighted"] = {m: fam_weighted(sub, m) for m in MODELS}
    for sname, s in slices(sub).items():
        res["vs"][sname] = {
            "with_bg_minus_crowd": bootstrap_diff(s, "with_background", "crowd"),
            "no_bg_minus_crowd": bootstrap_diff(s, "no_background", "crowd"),
            "with_bg_minus_no_bg": bootstrap_diff(s, "with_background", "no_background"),
            "with_bg_minus_platt": bootstrap_diff(s, "with_background", "platt"),
        }
    res["vs"]["family_weighted"] = {
        "with_bg_minus_crowd": bootstrap_diff(sub, "with_background", "crowd", True),
        "no_bg_minus_crowd": bootstrap_diff(sub, "no_background", "crowd", True),
        "with_bg_minus_no_bg": bootstrap_diff(sub, "with_background", "no_background", True),
    }
    for sname, s in slices(sub).items():
        res["direction"][sname] = {m: direction(s, m) for m in ("with_background", "no_background")}
    return res


def subsets(split_rows):
    return {
        "all": split_rows,
        "no_leak_flag": [r for r in split_rows if not r["leak_flag"]],
        "no_recall_yes_or_partial": [r for r in split_rows if not r["leak_flag"] and r["recall"] == "no"],
        "forecast_before_cutoff": [r for r in split_rows if r["forecast_as_of_utc"][:10] < CUTOFF],
        "forecast_after_cutoff": [r for r in split_rows if r["forecast_as_of_utc"][:10] >= CUTOFF],
        "resolves_after_cutoff_est": [r for r in split_rows if (r["expected_resolution_date"] or "") >= CUTOFF],
    }


results = {"platt_coef": platt_w.tolist(), "cutoff": CUTOFF, "splits": {}}
for split in ("validation", "test", "combined"):
    split_rows = rows if split == "combined" else [r for r in rows if r["split"] == split]
    results["splits"][split] = {name: report(s) for name, s in subsets(split_rows).items() if s}

leak = {
    "recall_counts": {v: sum(r["recall"] == v for r in rows) for v in ("yes", "partial", "no")},
    "recognised_with_bg": sum(r["recognised_with_bg"] for r in rows),
    "recognised_no_bg": sum(r["recognised_no_bg"] for r in rows),
    "leak_flag": sum(r["leak_flag"] for r in rows),
    "recalled_outcomes": sum(r["recall_correct"] is not None for r in rows),
    "recalled_correct": sum(bool(r["recall_correct"]) for r in rows),
    "recalled_rows": [{k: r[k] for k in ("id", "split", "question", "recalled_outcome", "recall_confidence", "outcome",
                                         "crowd", "with_background", "no_background")}
                      for r in rows if r["recall"] == "yes"],
}
results["leakage"] = leak

(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / "scores.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
with (HERE / "results" / "predictions.jsonl").open("w", encoding="utf-8") as h:
    for r in rows:
        h.write(json.dumps(r, ensure_ascii=False) + "\n")


# ---- print --------------------------------------------------------------------------------------
def fmt_ci(d):
    return "-" if d is None else f"{d['diff']:+.4f} [{d['ci95'][0]:+.4f},{d['ci95'][1]:+.4f}] {100 * d['share_a_better']:.0f}%"


for split, subs in results["splits"].items():
    for sname, res in subs.items():
        print(f"\n=== {split} / {sname}: {res['questions']} questions, {res['families']} families")
        print(f"{'slice':<16}{'n':>9}" + "".join(f"{m:>17}" for m in MODELS))
        for sl, b in res["brier"].items():
            n = b.get("n", ["", ""])
            print(f"{sl:<16}{str(n[0]) + '/' + str(n[1]) if n[0] != '' else '':>9}" + "".join(f"{b[m]:>17.5f}" for m in MODELS))
        print("  Brier diff [95% family CI] share-better:")
        for sl, v in res["vs"].items():
            print(f"  {sl:<15}" + " | ".join(f"{k}: {fmt_ci(d)}" for k, d in v.items()))
        print("  Direction (overall):")
        for m, d in res["direction"]["overall"].items():
            raw = (f"raw moved {d['moved']} (up {d['moved_up']}) acc {d.get('raw_accuracy', float('nan')):.3f} vs "
                   f"{d.get('raw_crowd_implied', float('nan')):.3f}, CI {d.get('raw_skill_ci95')}")
            cen = (f"centred acc {d.get('centred_accuracy', float('nan')):.3f} vs {d.get('centred_crowd_implied', float('nan')):.3f}"
                   f" skill {d.get('centred_skill', float('nan')):+.3f} CI {[round(x, 3) for x in d.get('centred_skill_ci95', [])]}")
            print(f"    {m:<16} mean|shift| {d['mean_abs_shift']:.3f}; {raw}; {cen}")
print("\nLeakage:", {k: v for k, v in leak.items() if k != "recalled_rows"})
