"""Item 4 helper: when did each TRAIN-split market resolve? (Platform settlement/close time.)
Used so a base-rate table for a test/validation question only counts train questions already resolved by its
cutoff. Reads only train.jsonl. Metaculus/other rows without API access get null.

Usage: python -X utf8 fetch_train_resolution_times.py OUT_JSON
"""
import json
import sys
import urllib.parse
import datetime as dt

from common import DATA, fetch_json, jl
from fetch_market_behaviour import KALSHI

out = {}
for r in jl(DATA / "train.jsonl"):
    plat, ident = r["event_key"].split(":", 1)
    t = None
    if plat == "kalshi":
        m = fetch_json(f"{KALSHI}/markets/{ident}", "kmarket") or fetch_json(f"{KALSHI}/historical/markets/{ident}", "khmarket")
        mk = (m or {}).get("market") or {}
        t = mk.get("settlement_ts") or mk.get("close_time") or mk.get("expiration_time")
    elif plat == "polymarket":
        obj = fetch_json("https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode(
            {"condition_ids": ident, "closed": "true"}), "pmarket")
        if obj:
            t = obj[0].get("closedTime") or obj[0].get("umaEndDate") or obj[0].get("endDate")
            if t and " " in t:
                t = t.replace(" ", "T").replace("+00", "+00:00")
    elif plat == "manifold":
        m = fetch_json(f"https://api.manifold.markets/v0/market/{ident}", "mmarket")
        if m and m.get("resolutionTime"):
            t = dt.datetime.fromtimestamp(m["resolutionTime"] / 1000, dt.timezone.utc).isoformat()
    out[r["event_key"]] = t
json.dump(out, open(sys.argv[1], "w"), indent=0)
print(sum(v is not None for v in out.values()), "of", len(out), "with resolution times")
