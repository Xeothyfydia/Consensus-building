"""Item 2: prices, at the moment of the crowd price, of (a) sibling markets in the same Kalshi/Polymarket event and
(b) markets on other venues or other events that a matcher judged to be the same event or logically linked.

Only markets created before the cutoff are used, and only their last price at or before the cutoff is reported.
Usage: python -X utf8 fetch_linked_markets.py MATCH_DIR OUT_JSONL
"""
import json
import sys
import urllib.parse
from pathlib import Path

from common import fetch_json, jl, questions, utc
from fetch_market_behaviour import KALSHI, kalshi, manifold, polymarket

MAX_SIBLINGS = 15


def last(d, cutoff):
    if not d:
        return None, None
    pts = d.get("hourly_last7d") or d.get("points")
    if not pts:
        return None, None
    p = pts[-1]
    return p["p"], round((cutoff.timestamp() - p["t"]) / 86400, 1)


def kalshi_price_at(series, ticker, cutoff):
    """Last hourly bid/ask midpoint in the 3 days up to the cutoff (cheap: one request)."""
    hi = int(cutoff.timestamp())
    q = urllib.parse.urlencode({"start_ts": hi - 3 * 86400, "end_ts": hi, "period_interval": 60})
    obj = fetch_json(f"{KALSHI}/series/{series}/markets/{ticker}/candlesticks?{q}", "kcandles_h3")
    if not obj or not obj.get("candlesticks"):
        obj = fetch_json(f"{KALSHI}/historical/markets/{ticker}/candlesticks?{q}", "khcandles_h3")
    best = None
    for c in (obj or {}).get("candlesticks", []):
        g = lambda k: (c.get(k) or {}).get("close_dollars", (c.get(k) or {}).get("close"))
        bid, ask = g("yes_bid"), g("yes_ask")
        if c["end_period_ts"] <= hi and bid is not None and ask is not None and 0 <= float(bid) <= float(ask) <= 1:
            best = (c["end_period_ts"], round((float(bid) + float(ask)) / 2, 4))
    return (best[1], round((hi - best[0]) / 86400, 2)) if best else (None, None)


def kalshi_siblings(ticker, cutoff):
    m = fetch_json(f"{KALSHI}/markets/{ticker}", "kmarket") or fetch_json(f"{KALSHI}/historical/markets/{ticker}", "khmarket")
    if not m or "market" not in m:
        return [], None
    ev = fetch_json(f"{KALSHI}/events/{m['market']['event_ticker']}?with_nested_markets=true", "keventn")
    ms = (ev or {}).get("markets") or (ev or {}).get("event", {}).get("markets") or []
    series = (ev or {}).get("event", {}).get("series_ticker")
    out = []
    for s in ms:
        if s["ticker"] == ticker or utc(s.get("open_time") or s["created_time"]) >= cutoff:
            continue
        p, age = kalshi_price_at(series, s["ticker"], cutoff)
        if p is not None:
            out.append({"title": s.get("yes_sub_title") or s.get("title"), "price_at_cutoff": p, "price_age_days": age})
        if len(out) >= MAX_SIBLINGS:
            break
    return out, (ev or {}).get("event", {}).get("mutually_exclusive")


def polymarket_price_at(s, cutoff):
    """Last hourly price in the 3 days up to the cutoff, from the event's own token ids (one request)."""
    toks, outs = json.loads(s.get("clobTokenIds") or "[]"), json.loads(s.get("outcomes") or "[]")
    if not toks:
        return None, None
    yes = toks[outs.index("Yes")] if "Yes" in outs else toks[0]
    hi = int(cutoff.timestamp())
    h = fetch_json("https://clob.polymarket.com/prices-history?" + urllib.parse.urlencode(
        {"market": yes, "startTs": hi - 3 * 86400, "endTs": hi, "fidelity": 60}), "phist_w3")
    xs = [x for x in (h or {}).get("history", []) if int(x["t"]) <= hi]
    if not xs:
        return None, None
    return float(xs[-1]["p"]), round((hi - int(xs[-1]["t"])) / 86400, 2)


def polymarket_siblings(cid, cutoff):
    obj = fetch_json("https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode(
        {"condition_ids": cid, "closed": "true"}), "pmarket") or fetch_json(
        "https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode({"condition_ids": cid}), "pmarket_open")
    if not obj or not obj[0].get("events"):
        return [], None
    ev = fetch_json(f"https://gamma-api.polymarket.com/events/{obj[0]['events'][0]['id']}", "pevent")
    out = []
    for s in (ev or {}).get("markets", []):
        c = s.get("createdAt") or s.get("startDate")
        if s.get("conditionId") == cid or not c or utc(c) >= cutoff:
            continue
        p, age = polymarket_price_at(s, cutoff)
        if p is not None:
            out.append({"title": s.get("groupItemTitle") or s.get("question"), "price_at_cutoff": p, "price_age_days": age})
        if len(out) >= MAX_SIBLINGS:
            break
    return out, bool(obj[0].get("negRisk"))


def main():
    matches = {r["id"]: r for p in sorted(Path(sys.argv[1]).glob("batch_*.jsonl")) for r in jl(p)}
    from concurrent.futures import ThreadPoolExecutor
    qs = sorted(questions().items())
    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(lambda kv: one(kv[0], kv[1], matches), qs))
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        for r in rows:
            out.write(json.dumps(r, ensure_ascii=False) + "\n")


def one(qid, q, matches):
    if True:
        plat, ident = q["event_key"].split(":", 1)
        cutoff = utc(q["crowd_observed_at_utc"])
        rec = {"same_event_group_siblings": [], "mutually_exclusive_group": None, "other_markets": []}
        if plat == "kalshi":
            rec["same_event_group_siblings"], rec["mutually_exclusive_group"] = kalshi_siblings(ident, cutoff)
        elif plat == "polymarket":
            rec["same_event_group_siblings"], rec["mutually_exclusive_group"] = polymarket_siblings(ident, cutoff)
        for m in (matches.get(qid) or {}).get("matches", [])[:6]:
            fn = {"polymarket": polymarket, "manifold": manifold}.get(m.get("platform"))
            if not fn or m.get("market_id") == ident:
                continue
            d, _ = fn(m["market_id"], cutoff)
            p, age = last(d, cutoff)
            if p is not None:
                rec["other_markets"].append({"platform": m["platform"], "title": m.get("title"), "relation": m.get("relation"),
                                             "how": m.get("how"), "price_at_cutoff": p, "price_age_days": age})
        if rec["same_event_group_siblings"]:
            rec["sum_of_sibling_prices_plus_target"] = round(sum(s["price_at_cutoff"] for s in rec["same_event_group_siblings"])
                                                             + q["crowd_probability"], 3)
        has = rec["same_event_group_siblings"] or rec["other_markets"]
        print(qid, flush=True)
        return {"id": qid, "linked_markets": rec if has else None}


if __name__ == "__main__":
    main()
