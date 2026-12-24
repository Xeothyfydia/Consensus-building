"""Score the pre-registered fourth set of state facts (new sibling markets, see select_sibling_checkpoints.py), after
forecasts are frozen. Adapted from score_cp_third.py; same metrics, but the "event" cluster is the parent Polymarket
event (siblings of one race share it). Optional earlier forecasts are pooled descriptively (cluster = their event).

Primary: state facts vs crowd on all sibling rows, Brier; passes if d < 0 and the 95% interval clustered by parent
event excludes zero. Family-clustered interval also reported.
Also reported: by split, crowd 0.3-0.9 and 0.1-0.3, rows with / without a timeline, moved rows, direction of moves,
by family, drop-k-best, and the earlier sets pooled with this one.
Labels for sibling rows: sibling_labels_DO_NOT_PROMPT.json (from Polymarket outcomePrices); others as score_cp.py.
Usage: python -X utf8 checkpoints/score_cp_sibling.py OUT_TXT SIBLING_FORECASTS_JSONL [EARLIER_FORECASTS_JSONL ...]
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

out = Path(sys.argv[1])
lab = {r["event_key"]: int(r["label"]) for r in jl(DATA / "train.jsonl")}
key = json.loads((ZS / "forecasts" / "key.json").read_text(encoding="utf-8"))
for p in jl(HERE.parent / "results" / "item3_hard_numbers_predictions.jsonl"):
    lab[key[p["id"]]["event_key"]] = int(p["outcome"])
lab.update(json.loads((HERE / "sibling_labels_DO_NOT_PROMPT.json").read_text(encoding="utf-8")))
R = {r["id"]: r for f in ("checkpoint_rows.jsonl", "fresh_rows.jsonl", "third_rows.jsonl", "sibling_rows.jsonl")
     for r in jl(HERE / f)}
for r in R.values():
    r["cluster"] = str(r.get("parent_event") or r["event_key"])
SF = {r["id"]: float(r["probability"]) for r in jl(sys.argv[2])}
fresh = sorted(SF)
earlier = []
for a in sys.argv[3:]:
    E = {r["id"]: float(r["probability"]) for r in jl(a)}
    SF.update(E)
    earlier += sorted(E)
y = {i: lab[R[i]["event_key"]] for i in SF}
c = {i: R[i]["crowd_probability"] for i in SF}
lines = []


def say(s=""):
    print(s)
    lines.append(s)


def cmp(name, ids):
    if len(ids) < 5:
        return
    a = np.array([SF[i] for i in ids]); b = np.array([c[i] for i in ids]); t = np.array([y[i] for i in ids], float)
    d = (a - t) ** 2 - (b - t) ** 2
    ev = boot(d, np.array([R[i]["cluster"] for i in ids]))
    fams = np.array([R[i]["family"] for i in ids])
    fam = boot(d, fams) if len(set(fams)) > 1 else None
    s = (f"  {name:40s} n={len(ids):3d} cl={len({R[i]['cluster'] for i in ids}):3d}  {((a - t) ** 2).mean():.5f} vs "
         f"{((b - t) ** 2).mean():.5f}  d {d.mean():+.4f} event-CI [{ev['ci95'][0]:+.4f},{ev['ci95'][1]:+.4f}] "
         f"{ev['share_better']:.0%}")
    if fam:
        s += f" | family-CI [{fam['ci95'][0]:+.4f},{fam['ci95'][1]:+.4f}] {fam['share_better']:.0%}"
    say(s)


sh = np.array([SF[i] - c[i] for i in fresh])
say(f"sibling rows: {len(fresh)}; kept at crowd {int((abs(sh) < 0.005).sum())}, up {int((sh >= 0.005).sum())}, "
    f"down {int((sh <= -0.005).sum())}, mean |shift| {abs(sh).mean():.4f}")
say("\n=== PRIMARY: state facts vs crowd, all sibling rows (cluster = parent event)")
cmp("all sibling rows", fresh)
say("\n=== other slices (sibling rows)")
cmp("with a timeline", [i for i in fresh if "Timeline (oldest" in R[i]["input"]])
cmp("without a timeline", [i for i in fresh if "Timeline (oldest" not in R[i]["input"]])
for sp in ("train", "validation", "test"):
    cmp(f"split={sp}", [i for i in fresh if R[i]["split"] == sp])
cmp("crowd 0.3-0.9", [i for i in fresh if 0.3 <= c[i] <= 0.9])
cmp("crowd 0.1-0.3", [i for i in fresh if c[i] < 0.3])
mv = [i for i in fresh if abs(SF[i] - c[i]) >= 0.005]
cmp("moved off crowd (>=0.005)", mv)
cmp("moved >= 0.05", [i for i in fresh if abs(SF[i] - c[i]) >= 0.05])
if mv:
    right = sum((SF[i] > c[i]) == (y[i] == 1) for i in mv)
    say(f"  moved rows pointing toward the outcome: {right} of {len(mv)}")
fam_d = {}
for i in fresh:
    fam_d.setdefault(R[i]["family"], []).append((SF[i] - y[i]) ** 2 - (c[i] - y[i]) ** 2)
say("\n=== by family (sibling rows, families with 5+ rows)")
for f, v in sorted(fam_d.items(), key=lambda kv: -len(kv[1])):
    if len(v) >= 5:
        say(f"  {f:32s} n={len(v):3d} d {np.mean(v):+.4f}")
d = sorted(((SF[i] - y[i]) ** 2 - (c[i] - y[i]) ** 2, i) for i in fresh)
tot = sum(x for x, _ in d)
say("\n=== robustness: drop the k best rows for state facts (sibling rows)")
for k in (1, 3, 5, 10):
    say(f"  drop {k:2d}: d {(tot - sum(x for x, _ in d[:k])) / (len(d) - k):+.4f}")
if earlier:
    say("\n=== descriptive: earlier non-midterm state-facts rows + sibling rows pooled (events repeat across sets)")
    cmp("pooled", earlier + fresh)
    cmp("pooled political", [i for i in earlier + fresh if R[i]["domain"] == "political"])
out.parent.mkdir(exist_ok=True)
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
