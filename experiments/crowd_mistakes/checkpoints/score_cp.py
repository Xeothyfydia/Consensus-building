"""Score the checkpoint arms once every arm's forecasts are frozen.

Outcomes: train events from training_data/.../train.jsonl labels; validation/test events from the 250-question
predictions file (results/item3_hard_numbers_predictions.jsonl, keyed by z-id -> event via key.json).
Each row is one checkpoint; numeric events contribute up to 5 checkpoints, so intervals cluster by EVENT (main) and
by FAMILY (stricter: us-midterms-2026 alone is one cluster holding 125 events).
Arms missing a row (hard numbers only covers numeric rows) are compared only where both arms have a forecast.
Usage: python -X utf8 checkpoints/score_cp.py ARM=FORECASTS_JSONL [...]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "zero_shot_background"))
from common import DATA, ZS, jl  # noqa: E402
from zs_metrics import boot  # noqa: E402

arms = dict(a.split("=", 1) for a in sys.argv[1:])
rows = {r["id"]: r for r in jl(HERE / "checkpoint_rows.jsonl")}
lab = {r["event_key"]: int(r["label"]) for r in jl(DATA / "train.jsonl")}
key = json.loads((ZS / "forecasts" / "key.json").read_text(encoding="utf-8"))
for p in jl(HERE.parent / "results" / "item3_hard_numbers_predictions.jsonl"):
    lab[key[p["id"]]["event_key"]] = int(p["outcome"])
F = {a: {r["id"]: float(r["probability"]) for r in jl(p)} for a, p in arms.items()}
ids = sorted(rows)
y = {i: lab[rows[i]["event_key"]] for i in ids}
c = {i: rows[i]["crowd_probability"] for i in ids}

SLICES = {"all": lambda r: True, "new events (train split)": lambda r: r["split"] == "train",
          "250-question events at other dates": lambda r: r["split"] != "train",
          "political": lambda r: r["domain"] == "political", "nonpolitical": lambda r: r["domain"] == "nonpolitical",
          "numeric": lambda r: r["numeric"], "non-numeric": lambda r: not r["numeric"],
          "excluding us-midterms-2026": lambda r: r["family"] != "us-midterms-2026"}
res = {}


def cmp(a, b, sel):
    s = [i for i in sel if (a == "crowd" or i in F[a]) and (b == "crowd" or i in F[b])]
    if len(s) < 5:
        return None
    pa = np.array([c[i] if a == "crowd" else F[a][i] for i in s])
    pb = np.array([c[i] if b == "crowd" else F[b][i] for i in s])
    yy = np.array([y[i] for i in s], float)
    d = (pa - yy) ** 2 - (pb - yy) ** 2
    ev = boot(d, np.array([rows[i]["event_key"] for i in s]))
    fa = boot(d, np.array([rows[i]["family"] for i in s]))
    return {"n": len(s), "events": len({rows[i]["event_key"] for i in s}), "families": len({rows[i]["family"] for i in s}),
            "brier_a": float(((pa - yy) ** 2).mean()), "brier_b": float(((pb - yy) ** 2).mean()), "diff": float(d.mean()),
            "ci_event": [round(x, 4) for x in ev["ci95"]], "better_event": round(ev["share_better"], 3),
            "ci_family": [round(x, 4) for x in fa["ci95"]], "better_family": round(fa["share_better"], 3)}


names = list(arms)
pairs = [(a, "crowd") for a in names] + [(a, b) for k, a in enumerate(names) for b in names[k + 1:]]
for sname, f in SLICES.items():
    sel = [i for i in ids if f(rows[i])]
    res[sname] = {f"{a} vs {b}": cmp(a, b, sel) for a, b in pairs}
    print(f"\n=== {sname}: {len(sel)} rows")
    for k, v in res[sname].items():
        if v:
            print(f"  {k:28s} n={v['n']:3d} ev={v['events']:3d} fam={v['families']:2d}  {v['brier_a']:.5f} vs {v['brier_b']:.5f}"
                  f"  d {v['diff']:+.4f} event-CI [{v['ci_event'][0]:+.4f},{v['ci_event'][1]:+.4f}] {v['better_event']:.0%}"
                  f" | family-CI [{v['ci_family'][0]:+.4f},{v['ci_family'][1]:+.4f}] {v['better_family']:.0%}")
beh = {}
for a in names:
    sh = np.array([F[a][i] - c[i] for i in F[a]])
    beh[a] = {"rows": len(sh), "kept": int((abs(sh) < 0.005).sum()), "up": int((sh >= 0.005).sum()),
              "down": int((sh <= -0.005).sum()), "mean_abs_shift": round(float(abs(sh).mean()), 4)}
print("\nbehaviour:", beh)
res["behaviour"] = beh
(HERE / "results").mkdir(exist_ok=True)
(HERE / "results" / "cp_scores.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
with open(HERE / "results" / "cp_predictions.jsonl", "w", encoding="utf-8") as h:
    for i in ids:
        r = rows[i]
        h.write(json.dumps({"id": i, "event_key": r["event_key"], "family": r["family"], "split": r["split"],
                            "domain": r["domain"], "numeric": r["numeric"], "outcome": y[i], "crowd": c[i],
                            **{a: F[a].get(i) for a in names}}) + "\n")
