"""Score the pre-registered fresh-row retest of state facts (see select_fresh_checkpoints.py), after forecasts are frozen.

Primary: state facts vs crowd on all fresh rows, Brier, 95% intervals clustered by event and by family.
Secondary: political rows. Also reported: nonpolitical, by split, by origin (new date / new event), rows moved off the
crowd, direction of moves, and (descriptive only) the 142 earlier non-midterm rows pooled with the fresh rows.
Outcomes come from the same sources as score_cp.py.
Usage: python -X utf8 checkpoints/score_cp_fresh.py OUT_TXT FRESH_FORECASTS_JSONL [EARLIER_REST_FORECASTS_JSONL]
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
origin = {k: v["origin"] for k, v in json.loads((HERE / "fresh_checkpoint_key.json").read_text(encoding="utf-8")).items()}
R = {r["id"]: r for f in ("checkpoint_rows.jsonl", "fresh_rows.jsonl") for r in jl(HERE / f)}
SF = {r["id"]: float(r["probability"]) for r in jl(sys.argv[2])}
fresh = sorted(SF)
earlier = []
if len(sys.argv) > 3:
    E = {r["id"]: float(r["probability"]) for r in jl(sys.argv[3])}
    SF.update(E)
    earlier = sorted(E)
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
    ev = boot(d, np.array([R[i]["event_key"] for i in ids]))
    fams = np.array([R[i]["family"] for i in ids])
    fam = boot(d, fams) if len(set(fams)) > 1 else None
    s = (f"  {name:40s} n={len(ids):3d} ev={len({R[i]['event_key'] for i in ids}):3d}  {((a - t) ** 2).mean():.5f} vs "
         f"{((b - t) ** 2).mean():.5f}  d {d.mean():+.4f} event-CI [{ev['ci95'][0]:+.4f},{ev['ci95'][1]:+.4f}] "
         f"{ev['share_better']:.0%}")
    if fam:
        s += f" | family-CI [{fam['ci95'][0]:+.4f},{fam['ci95'][1]:+.4f}] {fam['share_better']:.0%}"
    say(s)


sh = np.array([SF[i] - c[i] for i in fresh])
say(f"fresh rows: {len(fresh)}; kept at crowd {int((abs(sh) < 0.005).sum())}, up {int((sh >= 0.005).sum())}, "
    f"down {int((sh <= -0.005).sum())}, mean |shift| {abs(sh).mean():.4f}")
say("\n=== PRIMARY: state facts vs crowd, all fresh rows")
cmp("all fresh", fresh)
say("\n=== SECONDARY: political fresh rows")
cmp("political", [i for i in fresh if R[i]["domain"] == "political"])
say("\n=== other slices (fresh)")
cmp("nonpolitical", [i for i in fresh if R[i]["domain"] != "political"])
for sp in ("train", "validation", "test"):
    cmp(f"split={sp}", [i for i in fresh if R[i]["split"] == sp])
for o in ("new date", "new event"):
    cmp(f"origin={o}", [i for i in fresh if origin[i] == o])
mv = [i for i in fresh if abs(SF[i] - c[i]) >= 0.005]
cmp("moved off crowd (>=0.005)", mv)
cmp("moved >= 0.05", [i for i in fresh if abs(SF[i] - c[i]) >= 0.05])
if mv:
    right = sum((SF[i] > c[i]) == (y[i] == 1) for i in mv)
    say(f"  moved rows pointing toward the outcome: {right} of {len(mv)}")
fam_d = {}
for i in fresh:
    fam_d.setdefault(R[i]["family"], []).append((SF[i] - y[i]) ** 2 - (c[i] - y[i]) ** 2)
say("\n=== by family (fresh, families with 5+ rows)")
for f, v in sorted(fam_d.items(), key=lambda kv: -len(kv[1])):
    if len(v) >= 5:
        say(f"  {f:32s} n={len(v):3d} d {np.mean(v):+.4f}")
d = sorted(((SF[i] - y[i]) ** 2 - (c[i] - y[i]) ** 2, i) for i in fresh)
tot = sum(x for x, _ in d)
say("\n=== robustness: drop the k best rows for state facts (fresh)")
for k in (1, 3, 5, 10):
    say(f"  drop {k:2d}: d {(tot - sum(x for x, _ in d[:k])) / (len(d) - k):+.4f}")
if earlier:
    say("\n=== descriptive: earlier 142 non-midterm rows + fresh rows pooled (events repeat across the two sets)")
    cmp("pooled", earlier + fresh)
    cmp("pooled political", [i for i in earlier + fresh if R[i]["domain"] == "political"])
out.parent.mkdir(exist_ok=True)
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
