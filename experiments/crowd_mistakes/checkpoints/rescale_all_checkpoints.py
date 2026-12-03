"""Pre-registered retest of linked-market rescaling on every multi-checkpoint row not used in the 349-row check.

Background: on the 349 checkpoint rows, dividing the crowd price by the sum of prices in its mutually exclusive group
(target + same-event siblings, no limit on the sum; rule B2 in score_cheap_rules.py) beat the crowd by -0.0019 [-0.0037,
-0.0002]. The band-limited rule chosen in advance (B1) did nothing, so B2 needs a fresh test.

This script only fetches sibling prices (same method as fetch_linked_markets.py: last price at or before the crowd
time, siblings created before it, at most 15) and writes the rule's forecasts. It reads no labels. Commit its output
before running score_rescale_all.py.

Rule (primary): if the event is a mutually exclusive group and at least one sibling has a price, p = min(1, crowd / sum),
where sum = crowd + sibling prices. Otherwise p = crowd.
Pass: rule beats crowd on all rows not in the 349-row check, event-clustered 95% interval below zero.
Secondary: shrink-only version (only rows with sum > 1 change); rows changed; political / nonpolitical; by split;
by sum band (<1, 1-1.1, 1.1-1.3, >1.3).
Usage: python -X utf8 checkpoints/rescale_all_checkpoints.py CHECKPOINTS_JSONL OUT_JSONL
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import jl, utc  # noqa: E402
from fetch_linked_markets import kalshi_siblings, polymarket_siblings  # noqa: E402

used = {r["checkpoint_id"] for r in jl(HERE / "checkpoint_rows.jsonl")}
cps = [r for r in jl(sys.argv[1]) if r["checkpoint_id"] not in used]
print(len(cps), "checkpoints to fetch", flush=True)


def one(r):
    plat, ident = r["event_key"].split(":", 1)
    cutoff = utc(r["crowd_observed_at_utc"])
    crowd = float(r["crowd_probability"])
    sib, me = [], None
    try:
        if plat == "kalshi":
            sib, me = kalshi_siblings(ident, cutoff)
        elif plat == "polymarket":
            sib, me = polymarket_siblings(ident, cutoff)
    except Exception as exc:  # keep going; the row simply keeps the crowd price
        print("error", r["checkpoint_id"], exc, flush=True)
    s = round(crowd + sum(x["price_at_cutoff"] for x in sib), 4) if sib else None
    p = min(1.0, crowd / s) if me and s else crowd
    return {"checkpoint_id": r["checkpoint_id"], "event_key": r["event_key"], "family": r["family"],
            "domain": r["domain"], "split": r["split"], "crowd": crowd, "mutually_exclusive_group": me,
            "n_siblings": len(sib), "group_sum": s, "probability": round(p, 5)}


with ThreadPoolExecutor(8) as ex:
    out = list(ex.map(one, cps))
Path(sys.argv[2]).write_text("".join(json.dumps(o) + "\n" for o in out), encoding="utf-8")
print({"rows": len(out), "changed": sum(abs(o["probability"] - o["crowd"]) > 1e-9 for o in out),
       "me_groups": sum(bool(o["mutually_exclusive_group"]) for o in out)})
