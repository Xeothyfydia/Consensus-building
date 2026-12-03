"""Two cheap, model-free rules on top of frozen forecasts (written before any of these rules was scored).

A. "Trust only big moves" for state facts. A move smaller than T is reset to the crowd price. T is chosen from
   {0, 0.02, 0.03, 0.05, 0.08, 0.10} on the first 142 non-midterm rows (forecasts/state_facts_rest.jsonl) and then
   checked once on the 145 fresh rows (forecasts/state_facts_fresh.jsonl). The reverse direction (fit on fresh,
   check on the first set) is reported too.
B. Linked-market coherence on the 349 checkpoint rows (cp_linked_markets.jsonl), no model in the loop:
   B1 (primary, from the earlier 250-question hint): when the target sits in a mutually exclusive group whose prices
      (target + siblings) sum to between 0.80 and 1.25, divide the crowd price by that sum. Other rows keep the crowd.
   B2 (descriptive): the same with no limit on the sum.
   B3 (descriptive): average the crowd price with the same-event price on another venue, where one exists.
Outcomes come from the same sources as score_cp.py. 95% intervals are clustered by event and by family.
Usage: python -X utf8 checkpoints/score_cheap_rules.py OUT_TXT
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

lab = {r["event_key"]: int(r["label"]) for r in jl(DATA / "train.jsonl")}
key = json.loads((ZS / "forecasts" / "key.json").read_text(encoding="utf-8"))
for p in jl(HERE.parent / "results" / "item3_hard_numbers_predictions.jsonl"):
    lab[key[p["id"]]["event_key"]] = int(p["outcome"])
R = {r["id"]: r for f in ("checkpoint_rows.jsonl", "fresh_rows.jsonl") for r in jl(HERE / f)}
y = {i: lab[r["event_key"]] for i, r in R.items()}
c = {i: r["crowd_probability"] for i, r in R.items()}
lines = []


def say(s=""):
    print(s)
    lines.append(s)


def cmp(name, P, ids, base=None):
    ids = [i for i in ids if i in P]
    if len(ids) < 5:
        return None
    base = base or c
    a = np.array([P[i] for i in ids]); b = np.array([base[i] for i in ids]); t = np.array([y[i] for i in ids], float)
    d = (a - t) ** 2 - (b - t) ** 2
    ev = boot(d, np.array([R[i]["event_key"] for i in ids]))
    fam = boot(d, np.array([R[i]["family"] for i in ids]))
    say(f"  {name:44s} n={len(ids):3d}  {((a - t) ** 2).mean():.5f} vs {((b - t) ** 2).mean():.5f}  d {d.mean():+.4f} "
        f"event-CI [{ev['ci95'][0]:+.4f},{ev['ci95'][1]:+.4f}] {ev['share_better']:.0%} | "
        f"family-CI [{fam['ci95'][0]:+.4f},{fam['ci95'][1]:+.4f}] {fam['share_better']:.0%}")
    return d.mean()


def brier(P, ids):
    return float(np.mean([(P[i] - y[i]) ** 2 for i in ids]))


def gate(F, T):
    return {i: (p if abs(p - c[i]) >= T else c[i]) for i, p in F.items()}


# ---- A. trust only big moves
REST = {r["id"]: float(r["probability"]) for r in jl(HERE / "forecasts" / "state_facts_rest.jsonl")}
FRESH = {r["id"]: float(r["probability"]) for r in jl(HERE / "forecasts" / "state_facts_fresh.jsonl")}
GRID = [0, 0.02, 0.03, 0.05, 0.08, 0.10]
say("=== A. trust only big moves (state facts)")
for fit_name, FIT, chk_name, CHK in (("first 142", REST, "fresh 145", FRESH), ("fresh 145", FRESH, "first 142", REST)):
    curve = {T: brier(gate(FIT, T), sorted(FIT)) for T in GRID}
    best = min(GRID, key=lambda T: (round(curve[T], 6), -T))
    say(f" fit on {fit_name}: " + ", ".join(f"T={T}: {v:.5f}" for T, v in curve.items()) + f"  -> T={best}")
    G = gate(CHK, best)
    ids = sorted(CHK)
    cmp(f"check on {chk_name}: gated (T={best}) vs crowd", G, ids)
    cmp(f"check on {chk_name}: gated vs ungated", G, ids, base=CHK)
    cmp(f"check on {chk_name}: political, gated vs crowd", G, [i for i in ids if R[i]["domain"] == "political"])

# ---- B. linked-market coherence
LM = {r["id"]: r.get("linked_markets") or {} for r in jl(HERE / "cp_linked_markets.jsonl")}
cp_ids = sorted(i for i in R if not i.startswith("f"))


def rescale(lo, hi):
    out = {}
    for i in cp_ids:
        lm = LM.get(i, {})
        s = lm.get("sum_of_sibling_prices_plus_target")
        out[i] = min(1.0, c[i] / s) if lm.get("mutually_exclusive_group") and s and lo <= s <= hi else c[i]
    return out


def venue_avg():
    out = {}
    for i in cp_ids:
        o = [m["price_at_cutoff"] for m in LM.get(i, {}).get("other_markets") or []
             if m.get("relation") == "same_event" and m.get("price_at_cutoff") is not None]
        out[i] = (c[i] + o[0]) / 2 if o else c[i]
    return out


say("\n=== B. linked-market coherence (349 checkpoint rows; unchanged rows count as zero difference)")
for name, P in (("B1 rescale, sum in [0.80, 1.25]", rescale(0.80, 1.25)), ("B2 rescale, any sum", rescale(0, 99)),
                ("B3 average with other venue", venue_avg())):
    touched = [i for i in cp_ids if abs(P[i] - c[i]) > 1e-9]
    say(f" {name}: {len(touched)} rows changed")
    cmp("all 349 rows", P, cp_ids)
    cmp("changed rows only", P, touched)
    for dom in ("political", "nonpolitical"):
        cmp(f"changed rows, {dom}", P, [i for i in touched if R[i]["domain"] == dom])
    for sp in ("train", "validation", "test"):
        cmp(f"changed rows, split={sp}", P, [i for i in touched if R[i]["split"] == sp])
    cmp("changed rows, excluding us-midterms-2026", P, [i for i in touched if R[i]["family"] != "us-midterms-2026"])

Path(sys.argv[1]).write_text("\n".join(lines) + "\n", encoding="utf-8")
