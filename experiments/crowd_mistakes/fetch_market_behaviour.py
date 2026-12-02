"""Item 1: the market's own behaviour up to the moment of the crowd price shown to forecasters.

For each question, daily prices (and, where the platform exposes them, spread, volume and open interest) from the
market's opening up to crowd_observed_at_utc, never later. Summary features: price changes over 1/7/30 days, 30-day
range and volatility, days since the price last moved, market age, recent volume. Metaculus histories are not
available to this account, so Metaculus rows get no market data.

Usage: python -X utf8 fetch_market_behaviour.py OUT_JSONL
"""
import json
import math
import sys
import urllib.parse

from common import DAY, fetch_json, questions, utc

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"


def kalshi(ticker, cutoff):
    m = fetch_json(f"{KALSHI}/markets/{ticker}", "kmarket")
    if not m or "market" not in m:
        m = fetch_json(f"{KALSHI}/historical/markets/{ticker}", "khmarket")
    if not m or "market" not in m:
        return None, "market_not_found"
    mk = m["market"]
    e = fetch_json(f"{KALSHI}/events/{mk['event_ticker']}", "kevent")
    series = (e or {}).get("event", {}).get("series_ticker")
    opened = utc(mk.get("open_time") or mk["created_time"])
    pts, lo, hi = [], int(opened.timestamp()), int(cutoff.timestamp())
    while lo < hi:
        chi = min(hi, lo + 120 * DAY)
        q = urllib.parse.urlencode({"start_ts": lo, "end_ts": chi, "period_interval": 1440})
        obj = fetch_json(f"{KALSHI}/series/{series}/markets/{ticker}/candlesticks?{q}", "kcandles") if series else None
        if not obj or not obj.get("candlesticks"):
            obj = fetch_json(f"{KALSHI}/historical/markets/{ticker}/candlesticks?{q}", "khcandles")
        for c in (obj or {}).get("candlesticks", []):
            if c["end_period_ts"] > hi:
                continue
            g = lambda k: (c.get(k) or {}).get("close_dollars", (c.get(k) or {}).get("close"))
            bid, ask = g("yes_bid"), g("yes_ask")
            last = (c.get("price") or {}).get("close_dollars", (c.get("price") or {}).get("close"))
            bid, ask = (float(bid) if bid is not None else None), (float(ask) if ask is not None else None)
            mid = round((bid + ask) / 2, 4) if bid is not None and ask is not None and 0 <= bid <= ask <= 1 else None
            pts.append({"t": c["end_period_ts"], "p": mid if mid is not None else (float(last) if last else None),
                        "spread": round(ask - bid, 4) if mid is not None else None,
                        "volume": float(c.get("volume_fp") or c.get("volume") or 0),
                        "oi": float(c.get("open_interest_fp") or c.get("open_interest") or 0)})
        lo = chi
    hourly = []
    q = urllib.parse.urlencode({"start_ts": max(int(opened.timestamp()), hi - 3 * DAY), "end_ts": hi, "period_interval": 60})
    obj = fetch_json(f"{KALSHI}/series/{series}/markets/{ticker}/candlesticks?{q}", "kcandles_h") if series else None
    if not obj or not obj.get("candlesticks"):
        obj = fetch_json(f"{KALSHI}/historical/markets/{ticker}/candlesticks?{q}", "khcandles_h")
    for c in (obj or {}).get("candlesticks", []):
        g = lambda k: (c.get(k) or {}).get("close_dollars", (c.get(k) or {}).get("close"))
        bid, ask = g("yes_bid"), g("yes_ask")
        if c["end_period_ts"] <= hi and bid is not None and ask is not None and 0 <= float(bid) <= float(ask) <= 1:
            hourly.append({"t": c["end_period_ts"], "p": round((float(bid) + float(ask)) / 2, 4)})
    return {"platform": "kalshi", "opened": opened, "points": [p for p in pts if p["p"] is not None],
            "hourly_last7d": hourly}, None


def polymarket(cid, cutoff):
    obj = fetch_json("https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode(
        {"condition_ids": cid, "closed": "true"}), "pmarket")
    if not obj:
        obj = fetch_json("https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode({"condition_ids": cid}),
                         "pmarket_open")
    if not obj:
        return None, "market_not_found"
    mk = obj[0]
    toks, outs = json.loads(mk.get("clobTokenIds") or "[]"), json.loads(mk.get("outcomes") or "[]")
    if not toks:
        return None, "no_tokens"
    yes = toks[outs.index("Yes")] if "Yes" in outs else toks[0]
    opened = utc(mk.get("startDate") or mk.get("createdAt"))
    pts = []
    for fid in (1440, 60):
        h = fetch_json("https://clob.polymarket.com/prices-history?" + urllib.parse.urlencode(
            {"market": yes, "interval": "max", "fidelity": fid}), f"phist{fid}")
        xs = [{"t": int(x["t"]), "p": float(x["p"])} for x in (h or {}).get("history", [])
              if int(x["t"]) <= cutoff.timestamp()]
        if fid == 1440:
            pts = xs
        else:
            hourly = [x for x in xs if x["t"] > cutoff.timestamp() - 7 * DAY]
    return {"platform": "polymarket", "opened": opened, "points": pts, "hourly_last7d": hourly}, None


def manifold(mid, cutoff):
    m = fetch_json(f"https://api.manifold.markets/v0/market/{mid}", "mmarket")
    if not m or "createdTime" not in m:
        return None, "market_not_found"
    bets, before = [], None
    for _ in range(30):
        q = {"contractId": mid, "limit": 1000}
        if before:
            q["before"] = before
        page = fetch_json("https://api.manifold.markets/v0/bets?" + urllib.parse.urlencode(q), "mbets")
        if not page:
            break
        bets.extend(page)
        if len(page) < 1000:
            break
        before = page[-1]["id"]
    cut = cutoff.timestamp() * 1000
    daily, vol, users = {}, {}, set()
    for b in sorted(bets, key=lambda b: b.get("createdTime", 0)):
        if b.get("createdTime", 0) > cut or b.get("isCancelled"):
            continue
        if b.get("limitProb") is not None and not b.get("fills"):
            continue
        day = (int(b["createdTime"] / 1000) // DAY + 1) * DAY
        if b.get("probAfter") is not None:
            daily[day] = b["probAfter"]
        vol[day] = vol.get(day, 0) + abs(b.get("amount") or 0)
        users.add(b.get("userId"))
    pts = [{"t": t, "p": round(p, 4), "volume": round(vol.get(t, 0), 1)} for t, p in sorted(daily.items())]
    return {"platform": "manifold", "opened": utc_ms(m["createdTime"]), "points": pts, "bettors": len(users)}, None


def utc_ms(ms):
    import datetime as dt
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc)


def summarise(d, cutoff, crowd):
    pts = d["points"]
    if not pts:
        return None
    c = cutoff.timestamp()
    at = lambda days: next((p["p"] for p in reversed(pts) if p["t"] <= c - days * DAY), None)
    last30 = [p for p in pts if p["t"] > c - 30 * DAY]
    ps = [p["p"] for p in last30] or [pts[-1]["p"]]
    lo = [math.log(max(min(p, 0.995), 0.005) / (1 - max(min(p, 0.995), 0.005))) for p in ps]
    moves = [abs(b - a) for a, b in zip(lo, lo[1:])]
    still = 0
    for a, b in zip(reversed(pts[:-1]), reversed(pts[1:])):
        if abs(b["p"] - a["p"]) >= 0.005:
            break
        still += 1
    f = {"platform": d["platform"], "market_age_days": round((c - d["opened"].timestamp()) / DAY, 1),
         "last_daily_price": pts[-1]["p"], "crowd_shown": crowd,
         "change_1d": None if at(1) is None else round(pts[-1]["p"] - at(1), 4),
         "change_7d": None if at(7) is None else round(pts[-1]["p"] - at(7), 4),
         "change_30d": None if at(30) is None else round(pts[-1]["p"] - at(30), 4),
         "range_30d": [min(ps), max(ps)], "mean_abs_daily_logodds_move_30d": round(sum(moves) / len(moves), 3) if moves else 0,
         "days_price_unchanged": still}
    if d["platform"] == "kalshi":
        sp = [p["spread"] for p in pts[-7:] if p.get("spread") is not None]
        f.update(spread_now=pts[-1].get("spread"), median_spread_7d=sorted(sp)[len(sp) // 2] if sp else None,
                 volume_7d=round(sum(p["volume"] for p in pts if p["t"] > c - 7 * DAY)),
                 volume_30d=round(sum(p["volume"] for p in pts if p["t"] > c - 30 * DAY)),
                 volume_to_date=round(sum(p["volume"] for p in pts)), open_interest=pts[-1].get("oi"),
                 days_with_no_volume_last_14=sum(1 for p in pts if p["t"] > c - 14 * DAY and not p["volume"]))
    if d["platform"] == "manifold":
        f.update(bettors_to_date=d["bettors"], volume_mana_7d=round(sum(p["volume"] for p in pts if p["t"] > c - 7 * DAY)),
                 volume_mana_to_date=round(sum(p["volume"] for p in pts)))
    h = d.get("hourly_last7d") or []
    if h:
        f.update(last_hourly_price=h[-1]["p"], hours_since_last_hourly_price=round((c - h[-1]["t"]) / 3600, 1),
                 change_last_24h_hourly=round(h[-1]["p"] - next((x["p"] for x in h if x["t"] >= h[-1]["t"] - DAY), h[0]["p"]), 4),
                 hourly_price_changes_last_72h=sum(1 for a, b in zip(h, h[1:]) if a["t"] > c - 3 * DAY and abs(b["p"] - a["p"]) >= 0.005),
                 hourly_prices_last_24h=[x["p"] for x in h if x["t"] > c - DAY])
    f["note"] = ("crowd_shown is the price at the crowd timestamp; daily prices close earlier, so the latest hourly "
                 "price is the closest comparison")
    f["daily_prices_last_30d"] = [[__import__("datetime").datetime.fromtimestamp(p["t"], __import__("datetime").timezone.utc).strftime("%m-%d"), p["p"]]
                                  for p in last30]
    f["weekly_prices_before"] = [[__import__("datetime").datetime.fromtimestamp(p["t"], __import__("datetime").timezone.utc).strftime("%Y-%m-%d"), p["p"]]
                                 for p in pts if p["t"] <= c - 30 * DAY][::-7][::-1][-12:]
    return f


def main():
    out = open(sys.argv[1], "w", encoding="utf-8")
    stats = {}
    for qid, q in sorted(questions().items()):
        plat, ident = q["event_key"].split(":", 1)
        cutoff = utc(q["crowd_observed_at_utc"])
        d, err = (None, "no_history_access") if plat == "metaculus" else \
            {"kalshi": kalshi, "polymarket": polymarket, "manifold": manifold}[plat](ident, cutoff)
        f = summarise(d, cutoff, q["crowd_probability"]) if d else None
        if d and not f:
            err = "no_points_before_cutoff"
        stats[err or "ok"] = stats.get(err or "ok", 0) + 1
        out.write(json.dumps({"id": qid, "market_behaviour": f, "missing_reason": err}, ensure_ascii=False) + "\n")
        out.flush()
    print(stats)


if __name__ == "__main__":
    main()
