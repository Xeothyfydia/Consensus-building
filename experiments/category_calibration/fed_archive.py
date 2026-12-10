"""Rebuild fed_archive.csv from settled Kalshi FED threshold contracts."""
import csv
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

BASE = "https://api.elections.kalshi.com/trade-api/v2/historical/markets"
DAY = 86400
def fetch(path, **params):
    for attempt in range(4):
        try:
            with urlopen(BASE + path + "?" + urlencode(params), timeout=25) as page:
                return json.load(page)
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)

def observations(m, horizons=(7, 14, 28)):
    close = int(datetime.fromisoformat(m["close_time"]).timestamp())
    candles = fetch("/" + m["ticker"] + "/candlesticks", start_ts=close-30*DAY,
                    end_ts=close-(min(horizons)-1)*DAY, period_interval=1440)["candlesticks"]
    rows = []
    for horizon in horizons:
        cutoff = close - horizon*DAY
        recent = [c for c in candles if cutoff-DAY < c["end_period_ts"] <= cutoff and float(c["volume"]) > 0]
        if not recent:
            continue
        c = max(recent, key=lambda v: v["end_period_ts"])
        bid, ask = (c[k]["close"] for k in ("yes_bid", "yes_ask"))
        if bid is None or ask is None:
            continue
        bid, ask = float(bid), float(ask)
        if not 0 <= bid <= ask <= 1 or ask-bid > .10000001:
            continue
        p = round((bid+ask)/2, 6)
        q = round(min(1, p+.02) if p>.5 else max(0, p-.02) if p<.5 else p, 6)
        rows.append((m["event_ticker"], horizon, m["ticker"], m["close_time"],
                     datetime.fromtimestamp(c["end_period_ts"], timezone.utc).isoformat(), bid, ask, p, q, int(m["result"]=="yes")))
    return rows

def collect(markets, filename, horizons=(7, 14, 28)):
    from functools import partial
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = [r for group in pool.map(partial(observations, horizons=horizons), markets) for r in group]
    best = {}
    for row in sorted(rows, key=lambda r: (round(abs(r[7]-.5), 6), r[2])):
        best.setdefault(row[:2], row)
    with Path(__file__).with_name(filename).open("w") as f:
        writer = csv.writer(f)
        writer.writerow("meeting,days,ticker,market_close,candle_end,bid,ask,crowd,adjusted,yes".split(","))
        writer.writerows(sorted(best.values()))
    print(len(markets), len(best))


if __name__ == "__main__":
    markets = []
    for year in (24, 25):
        for month in "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split():
            page = fetch("", event_ticker=f"FED-{year}{month}", limit=100)
            assert not page["cursor"]
            markets.extend(m for m in page["markets"] if m["result"] in ("yes","no") and "upper bound" in m["title"].lower() and "above" in m["title"].lower())
    collect(markets, "fed_archive.csv")
