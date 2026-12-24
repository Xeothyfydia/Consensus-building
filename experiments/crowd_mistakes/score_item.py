"""Score one information item once its forecasts are frozen.

Compares the item arm with the crowd, Platt, the long-background arm (same base inputs, no extra item) and the
expert-views arm, on test, validation and all rows, and on rows where the item had data. Also checks the forecasters'
stated "reasons the crowd is wrong": was the side they pointed to right more often than the crowd price implied?

Usage: python -X utf8 score_item.py ITEM_NAME FORECASTS_JSONL ITEM_FIELD ITEM_DATA_JSONL
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ZS = HERE.parents[0] / "zero_shot_background"
sys.path.insert(0, str(ZS))
from zs_metrics import boot, jl, table  # noqa: E402

name, fc_path, field, data_path = sys.argv[1], Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
prev = {r["id"]: r for r in jl(ZS / "results" / "experts_predictions.jsonl")}
fc = {r["id"]: r for r in jl(fc_path)}
has = {r["id"]: r.get(field) not in (None, [], {}, "") for r in jl(data_path)}
assert set(fc) == set(prev) == set(has), "id sets differ"
rows = [dict(r, item=float(fc[i]["probability"]), has_item=has[i]) for i, r in sorted(prev.items())]
models = ("crowd", "platt", "long_background", "experts", "item")
comps = (("item", "crowd"), ("item", "platt"), ("item", "long_background"))
res = {}
for split in ("test", "validation", "combined"):
    s = rows if split == "combined" else [r for r in rows if r["split"] == split]
    res[split] = table(f"{name} / {split}", s, models, comps)
    res[split + "_with_item"] = table(f"{name} / {split}, rows with item data", [r for r in s if r["has_item"]], models, comps)
# early vs late (forecast date)
for tag, f in (("before_sep", lambda r: r["forecast_as_of_utc"] < "2026-09"), ("from_sep", lambda r: r["forecast_as_of_utc"] >= "2026-09")):
    s = [r for r in rows if r["split"] == "test" and f(r)]
    y = np.array([r["outcome"] for r in s], float)
    d = (np.array([r["item"] for r in s]) - y) ** 2 - (np.array([r["crowd"] for r in s]) - y) ** 2
    res["test_" + tag] = dict(n=len(s), **boot(d, np.array([r["family"] for r in s])))
# reasons the crowd is wrong
claims = []
for r in rows:
    for c in fc[r["id"]].get("reasons_crowd_wrong") or []:
        if c.get("points_to") in ("Yes", "No"):
            claims.append({"right": int((c["points_to"] == "Yes") == bool(r["outcome"])),
                           "base": r["crowd"] if c["points_to"] == "Yes" else 1 - r["crowd"],
                           "family": r["family"], "strength": c.get("strength"), "split": r["split"]})


def summ(cs):
    if len(cs) < 2:
        return None
    d = np.array([c["right"] - c["base"] for c in cs])
    b = boot(d, np.array([c["family"] for c in cs]))
    return {"n": len(cs), "hit_rate": round(float(np.mean([c["right"] for c in cs])), 3),
            "crowd_implied": round(float(np.mean([c["base"] for c in cs])), 3), "excess": round(float(d.mean()), 3),
            "ci95": [round(x, 3) for x in b["ci95"]]}


res["reasons"] = {"all": summ(claims), "test": summ([c for c in claims if c["split"] == "test"]),
                  **{f"strength_{s}": summ([c for c in claims if c["strength"] == s]) for s in ("weak", "moderate", "strong")}}
shift = np.array([r["item"] - r["crowd"] for r in rows])
res["behaviour"] = {"kept_at_crowd": int((np.abs(shift) < 0.005).sum()), "moved_up": int((shift >= 0.005).sum()),
                    "moved_down": int((shift <= -0.005).sum()), "mean_abs_shift": round(float(np.abs(shift).mean()), 4),
                    "rows_with_item": sum(has.values()), "recognised": sum(bool(f.get("recognised_outcome")) for f in fc.values())}
print("\nby date (test):", {k: res[k] for k in ("test_before_sep", "test_from_sep")})
print("reasons:", json.dumps(res["reasons"]))
print("behaviour:", res["behaviour"])
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / f"{name}_scores.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
with (HERE / "results" / f"{name}_predictions.jsonl").open("w", encoding="utf-8") as h:
    for r in rows:
        h.write(json.dumps({k: r[k] for k in ("id", "split", "family", "domain", "outcome", "crowd", "platt", "item", "has_item")}) + "\n")
