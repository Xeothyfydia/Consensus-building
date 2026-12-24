"""Test 4 follow-up: which pieces of information did the forecaster say the crowd over- or underweighted, and was it
right? Also checks whether the experts' own lean beats the crowd's side of 50%.

Run after score_experts.py. Writes results/experts_misweighting.json.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from zs_metrics import FC, boot, jl  # noqa: E402

rows = {r["id"]: r for r in jl(HERE / "results" / "experts_predictions.jsonl")}
fc = {r["id"]: r for r in jl(FC / "experts.jsonl")}
views = {r["id"]: r["experts"] for r in jl(FC / "expert_views.jsonl")}
CATS = [("polls", r"\bpoll|survey|quaest|datafolha|lead(s|ing)? (by|with)|points? ahead|seats?\b"),
        ("official statements / schedule", r"official|government|minister|announce|statement|schedul|calendar|deadline|vote on|committee|filing"),
        ("time remaining / base rate", r"time (left|remaining)|days? (left|remain)|window|base rate|historical|histor|typically|usually|precedent|status quo|short"),
        ("expert / analyst views", r"expert|analyst|economist|forecast(er)?s?\b|consensus|think tank"),
        ("prices / data trend", r"price|trend|data|inventory|inflation|rate|index|level|average|eia|cpi"),
        ("conflict / diplomacy", r"ceasefire|talks|negotiat|deal|war|strike|sanction|military")]


def cat(text):
    t = text.lower()
    return next((c for c, rx in CATS if re.search(rx, t)), "other")


claims = []
for qid, f in fc.items():
    y = rows[qid]["outcome"]
    for m in f.get("misweighted") or []:
        if m.get("points_to") not in ("Yes", "No"):
            continue
        claims.append({"id": qid, "split": rows[qid]["split"], "family": rows[qid]["family"],
                       "political": rows[qid]["domain"] == "political", "cat": cat(m.get("info", "") + " " + m.get("why", "")),
                       "weighting": m.get("crowd_weighting"), "points_to": m["points_to"],
                       "right": int((m["points_to"] == "Yes") == bool(y)), "crowd": rows[qid]["crowd"],
                       "moved": abs(f["probability"] - rows[qid]["crowd"]) >= 0.005})


def summ(cs):
    if not cs:
        return None
    r = np.array([c["right"] for c in cs])
    # baseline: how often the side the claim points to was the crowd's favoured side's truth rate
    base = np.array([c["crowd"] if c["points_to"] == "Yes" else 1 - c["crowd"] for c in cs])
    b = boot(r - base, np.array([c["family"] for c in cs])) if len({c["family"] for c in cs}) > 1 else None
    return {"n": len(cs), "families": len({c["family"] for c in cs}), "hit_rate": round(float(r.mean()), 3),
            "crowd_implied_rate": round(float(base.mean()), 3), "excess": round(float(r.mean() - base.mean()), 3),
            "excess_ci95_family_bootstrap": [round(x, 3) for x in b["ci95"]] if b else None}


out = {"all_claims": summ(claims), "by_split": {}, "by_category": {}, "by_weighting": {}, "by_political": {},
       "acted_on": summ([c for c in claims if c["moved"]]), "not_acted_on": summ([c for c in claims if not c["moved"]])}
for key, field in (("by_split", "split"), ("by_category", "cat"), ("by_weighting", "weighting"),
                   ("by_political", "political")):
    g = defaultdict(list)
    for c in claims:
        g[str(c[field])].append(c)
    out[key] = {k: summ(v) for k, v in sorted(g.items())}

# expert lean vs crowd side: majority of Yes/No leans per question
lean = []
for qid, ev in views.items():
    ls = [e.get("leans") for e in ev if e.get("leans") in ("Yes", "No")]
    if not ls or ls.count("Yes") == ls.count("No"):
        continue
    side = "Yes" if ls.count("Yes") > ls.count("No") else "No"
    r = rows[qid]
    lean.append({"split": r["split"], "expert_right": int((side == "Yes") == bool(r["outcome"])),
                 "crowd_right": int((r["crowd"] >= 0.5) == bool(r["outcome"])),
                 "disagree": (side == "Yes") != (r["crowd"] >= 0.5),
                 "crowd_conf": max(r["crowd"], 1 - r["crowd"])})
for name, sub in (("all", lean), ("test", [x for x in lean if x["split"] == "test"]),
                  ("disagree_with_crowd", [x for x in lean if x["disagree"]])):
    out["expert_lean_" + name] = {"n": len(sub), "expert_lean_accuracy": round(float(np.mean([x["expert_right"] for x in sub])), 3) if sub else None,
                                  "crowd_side_accuracy": round(float(np.mean([x["crowd_right"] for x in sub])), 3) if sub else None,
                                  "mean_crowd_confidence": round(float(np.mean([x["crowd_conf"] for x in sub])), 3) if sub else None}
(HERE / "results" / "experts_misweighting.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))

# experts minus crowd Brier, split by forecast date
from zs_metrics import sq  # noqa: E402
preds = list(rows.values())
dates = {}
for name, f in (("before_2026_09_01", lambda r: r["forecast_as_of_utc"] < "2026-09"),
                ("from_2026_09_01", lambda r: r["forecast_as_of_utc"] >= "2026-09")):
    for sp in ("test", "combined"):
        s = [r for r in preds if f(r) and (sp == "combined" or r["split"] == sp)]
        y = np.array([r["outcome"] for r in s], float)
        d = sq(np.array([r["experts"] for r in s]), y) - sq(np.array([r["crowd"] for r in s]), y)
        dates[f"{name}_{sp}"] = dict(n=len(s), **boot(d, np.array([r["family"] for r in s])))
out["experts_minus_crowd_by_date"] = dates
(HERE / "results" / "experts_misweighting.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(dates, indent=1))
