"""Build gated forecast batches that carry several information items at once.

Same base rows, batch composition and date order as build_item_batches.py; each listed item's field is added.

Usage: python -X utf8 build_combo_batches.py OUT_DIR ITEM_NUMBER [ITEM_NUMBER ...]   (e.g. 2 3 4)
"""
import json
import sys
from pathlib import Path

from common import ZS, jl

HERE = Path(__file__).resolve().parent
ITEMS = {1: ("market_behaviour", "market_behaviour.jsonl"), 2: ("linked_markets", "linked_markets.jsonl"),
         3: ("hard_numbers", "hard_numbers.jsonl"), 4: ("base_rates", "base_rates.jsonl"),
         5: ("rules_and_precedents", "rules_precedents.jsonl")}
out, nums = Path(sys.argv[1]), [int(x) for x in sys.argv[2:]]
data = {n: {r["id"]: r.get(ITEMS[n][0]) for r in jl(HERE / "data" / ITEMS[n][1])} for n in nums}
out.mkdir(parents=True, exist_ok=True)
have = {ITEMS[n][0]: 0 for n in nums}
for p in sorted((ZS / "blinded_inputs" / "mispricing").glob("batch_*.jsonl")):
    rows = sorted(jl(p), key=lambda r: (r["forecast_as_of_utc"], r["id"]))
    for r in rows:
        for n in nums:
            f = ITEMS[n][0]
            r[f] = data[n].get(r["id"])
            have[f] += r[f] not in (None, [], {}, "")
    (out / p.name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
print({"items": nums, "rows_with_each": have})
