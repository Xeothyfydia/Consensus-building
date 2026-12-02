"""Score test 4 (expert views + over/underweighting prompt) once its forecasts are frozen.

Inputs: forecasts/experts.jsonl (forecasts), forecasts/expert_views.jsonl (audited expert notes per question),
results/mispricing_predictions.jsonl (earlier arms, labels, exposure flags). This arm uses the leak-free batching
of test 3, so every row is clean; comparisons with the earlier arms use rows clean in every arm.

Also scores the experts' own stated probabilities (mean per question, where any expert gave one) against the crowd.
Usage: python -X utf8 score_experts.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from zs_metrics import FC, boot, jl, sq, table  # noqa: E402

prev = {r["id"]: r for r in jl(HERE / "results" / "mispricing_predictions.jsonl")}
fc = {r["id"]: r for r in jl(FC / "experts.jsonl")}
views = {r["id"]: r for r in jl(FC / "expert_views.jsonl")}
assert set(fc) == set(prev) == set(views)
rows = []
for qid, r in sorted(prev.items()):
    ev = views[qid].get("experts") or []
    probs = [e["stated_probability"] for e in ev if isinstance(e.get("stated_probability"), (int, float))]
    probs = [p / 100 if p > 1 else p for p in probs]
    rows.append(dict(r, experts=float(fc[qid]["probability"]), recognised_ex=bool(fc[qid].get("recognised_outcome")),
                     n_experts=len(ev), expert_mean_prob=float(np.mean(probs)) if probs else None,
                     n_misweighted=len(fc[qid].get("misweighted") or [])))

models = ("crowd", "platt", "no_background", "long_background", "mispricing", "experts")
comps = (("experts", "crowd"), ("experts", "long_background"), ("experts", "mispricing"), ("experts", "platt"))
results = {"coverage": {"rows_with_experts": sum(r["n_experts"] > 0 for r in rows),
                        "expert_notes": sum(r["n_experts"] for r in rows),
                        "rows_with_stated_probability": sum(r["expert_mean_prob"] is not None for r in rows)}}
print("Coverage:", results["coverage"])
for split in ("test", "validation", "combined"):
    s = rows if split == "combined" else [r for r in rows if r["split"] == split]
    results[split + "_all"] = table(f"Experts / {split}, all rows", s, ("crowd", "platt", "mispricing", "experts"),
                                    (("experts", "crowd"), ("experts", "platt"), ("experts", "mispricing")))
    results[split + "_clean"] = table(f"Experts / {split}, rows clean in every arm", [r for r in s if not r["exposed"]],
                                      models, comps)
    results[split + "_with_experts"] = table(f"Experts / {split}, rows with at least one expert view",
                                             [r for r in s if r["n_experts"] > 0], ("crowd", "platt", "mispricing", "experts"),
                                             (("experts", "crowd"), ("experts", "mispricing")))

# experts' own stated probabilities vs crowd
s = [r for r in rows if r["expert_mean_prob"] is not None]
if s:
    y = np.array([r["outcome"] for r in s], float)
    e = np.clip(np.array([r["expert_mean_prob"] for r in s]), 0.005, 0.995)
    c = np.array([r["crowd"] for r in s])
    fam = np.array([r["family"] for r in s])
    results["expert_stated_probability"] = {"n": len(s), "expert_mean_brier": float(sq(e, y).mean()),
                                            "crowd_brier": float(sq(c, y).mean()),
                                            "expert_minus_crowd": boot(sq(e, y) - sq(c, y), fam)}
    print("\nExperts' own stated probabilities:", json.dumps(results["expert_stated_probability"]))

shift = np.array([r["experts"] - r["crowd"] for r in rows])
results["behaviour"] = {"kept_at_crowd": int((np.abs(shift) < 0.005).sum()), "moved_up": int((shift >= 0.005).sum()),
                        "moved_down": int((shift <= -0.005).sum()), "mean_abs_shift": float(np.abs(shift).mean()),
                        "recognised": sum(r["recognised_ex"] for r in rows)}
print("Behaviour:", results["behaviour"])
(HERE / "results" / "experts_scores.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
with (HERE / "results" / "experts_predictions.jsonl").open("w", encoding="utf-8") as h:
    for r in rows:
        h.write(json.dumps(r, ensure_ascii=False) + "\n")
