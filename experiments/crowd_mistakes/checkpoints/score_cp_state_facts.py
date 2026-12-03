"""Score the state-facts arm on the non-numeric checkpoint rows, after its forecasts are frozen.

Compares state_facts with the crowd and with the 2+3+4 mix on the rows it covers, and builds the composite rule
"state facts where present, hard numbers on numeric rows, crowd elsewhere" over all 349 rows.
Intervals cluster by event (and by family where there is more than one).
Usage: python -X utf8 checkpoints/score_cp_state_facts.py OUT_TXT FORECASTS_JSONL [FORECASTS_JSONL ...]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "zero_shot_background"))
from zs_metrics import boot  # noqa: E402


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


out = Path(sys.argv[1])
SF = {}
for p in sys.argv[2:]:
    SF.update({r["id"]: float(r["probability"]) for r in jl(p)})
P = {r["id"]: r for r in jl(HERE / "results" / "cp_predictions.jsonl")}
DOM = {r["id"]: r.get("domain") for r in jl(HERE / "checkpoint_rows.jsonl")}
lines = []


def say(s=""):
    print(s)
    lines.append(s)


def cmp(name, ids, fa, fb):
    ids = [i for i in ids if fa(i) is not None and fb(i) is not None]
    if len(ids) < 5:
        return
    y = np.array([P[i]["outcome"] for i in ids], float)
    a = np.array([fa(i) for i in ids]); b = np.array([fb(i) for i in ids])
    d = (a - y) ** 2 - (b - y) ** 2
    ev = boot(d, np.array([P[i]["event_key"] for i in ids]))
    fams = {P[i]["family"] for i in ids}
    fam = boot(d, np.array([P[i]["family"] for i in ids])) if len(fams) > 1 else None
    s = (f"  {name:44s} n={len(ids):3d} ev={len({P[i]['event_key'] for i in ids}):3d}  "
         f"{((a - y) ** 2).mean():.5f} vs {((b - y) ** 2).mean():.5f}  d {d.mean():+.4f} "
         f"event-CI [{ev['ci95'][0]:+.4f},{ev['ci95'][1]:+.4f}] {ev['share_better']:.0%}")
    if fam:
        s += f" | family-CI [{fam['ci95'][0]:+.4f},{fam['ci95'][1]:+.4f}] {fam['share_better']:.0%}"
    say(s)


crowd = lambda i: P[i]["crowd"]
sf = lambda i: SF.get(i)
mix = lambda i: P[i]["combo_2_3_4"]
hn_else_crowd = lambda i: P[i]["hard_numbers"] if P[i]["hard_numbers"] is not None else P[i]["crowd"]
comp = lambda i: SF[i] if i in SF else hn_else_crowd(i)

cov = sorted(SF)
say(f"state-facts forecasts: {len(cov)} rows, {len({P[i]['event_key'] for i in cov})} events")
sh = np.array([SF[i] - P[i]["crowd"] for i in cov])
say(f"behaviour: kept at crowd {int((abs(sh) < 0.005).sum())}, up {int((sh >= 0.005).sum())}, "
    f"down {int((sh <= -0.005).sum())}, mean |shift| {abs(sh).mean():.4f}")
slices = {"covered rows": cov,
          "covered, us-midterms-2026": [i for i in cov if P[i]["family"] == "us-midterms-2026"],
          "covered, other families": [i for i in cov if P[i]["family"] != "us-midterms-2026"],
          "covered, other families, political": [i for i in cov if P[i]["family"] != "us-midterms-2026"
                                                  and DOM[i] == "political"],
          "covered, other families, nonpolitical": [i for i in cov if P[i]["family"] != "us-midterms-2026"
                                                     and DOM[i] != "political"],
          "covered, moved off crowd": [i for i in cov if abs(SF[i] - P[i]["crowd"]) >= 0.005],
          "covered, moved >= 0.05": [i for i in cov if abs(SF[i] - P[i]["crowd"]) >= 0.05]}
for nm, ids in slices.items():
    if not ids:
        continue
    say(f"\n=== {nm}: {len(ids)} rows")
    cmp("state_facts vs crowd", ids, sf, crowd)
    cmp("state_facts vs combo_2_3_4", ids, sf, mix)
    cmp("combo_2_3_4 vs crowd", ids, mix, crowd)
say("\n=== all 349 rows: composite rule (state facts / hard numbers / crowd)")
allids = sorted(P)
cmp("composite vs crowd", allids, comp, crowd)
cmp("composite vs hard-numbers-else-crowd", allids, comp, hn_else_crowd)
cmp("composite vs combo_2_3_4", allids, comp, mix)
if any(P[i]["family"] == "us-midterms-2026" for i in SF):
    comp_nm = lambda i: SF[i] if i in SF and P[i]["family"] != "us-midterms-2026" else hn_else_crowd(i)
    say("\n=== all 349 rows: composite without midterm state facts (crowd kept on midterm rows)")
    cmp("composite-no-midterms vs crowd", allids, comp_nm, crowd)
    cmp("composite-no-midterms vs hard-numbers-else-crowd", allids, comp_nm, hn_else_crowd)
    cmp("composite-no-midterms vs combo_2_3_4", allids, comp_nm, mix)
# direction check on rows that moved
mv = [i for i in cov if abs(SF[i] - P[i]["crowd"]) >= 0.005]
if mv:
    right = sum((SF[i] > P[i]["crowd"]) == (P[i]["outcome"] == 1) for i in mv)
    say(f"\nmoved rows pointing toward the outcome: {right} of {len(mv)}")
out.parent.mkdir(exist_ok=True)
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
