"""All listed BoE and ECB meeting threshold events through 2025, using Fed quote filters."""
import json
from urllib.request import urlopen
from fed_archive import collect, fetch

markets = []
for series in ("KXBOE", "KXECB", "KXCBDECISIONEU", "KXCBDECISIONENGLAND"):
    url = "https://api.elections.kalshi.com/trade-api/v2/events?limit=200&series_ticker=" + series
    with urlopen(url) as response:
        page = json.load(response)
    assert not page["cursor"]
    for event in page["events"]:
        key = event["event_ticker"]
        if key.split("-")[1][:2] not in {"23", "24", "25"} or key == "ECB-24MAY08":
            continue  # May 8 was not an ECB monetary policy decision.
        settled = fetch("", event_ticker=key, limit=100)
        assert not settled["cursor"]
        markets.extend(m for m in settled["markets"] if m["result"] in ("yes", "no") and ("above" in m["title"].lower() or series.startswith("KXCBDECISION")))
collect(markets, "bank_cycles.csv", horizons=(1, 3, 7, 14, 28))
