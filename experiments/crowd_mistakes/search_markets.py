"""Search helper for item 2 matchers: lists Polymarket and Manifold markets matching a query that were CREATED
BEFORE the cutoff. Prints only ids, titles and creation dates: no prices, volumes, close dates or resolutions.

python3 search_markets.py "QUERY" CUTOFF_ISO
"""
import datetime as dt
import json
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "consensus-building-research/0.1"}


def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            return json.loads(r.read())
    except Exception as exc:  # noqa: BLE001
        print(f"(search failed: {exc})")
        return None


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


q, cutoff = sys.argv[1], ts(sys.argv[2])
rows = []
d = get("https://gamma-api.polymarket.com/public-search?" + urllib.parse.urlencode(
    {"q": q, "limit_per_type": 10, "events_status": "all"}))
for e in (d or {}).get("events", []):
    for m in e.get("markets", []):
        c = m.get("createdAt") or m.get("startDate")
        if c and ts(c) < cutoff:
            rows.append(("polymarket", m.get("conditionId"), m.get("question"), "created " + c[:10]))
d = get("https://api.manifold.markets/v0/search-markets?" + urllib.parse.urlencode({"term": q, "limit": 20}))
for m in d or []:
    c = dt.datetime.fromtimestamp(m["createdTime"] / 1000, dt.timezone.utc)
    if c < cutoff and m.get("outcomeType") == "BINARY":
        rows.append(("manifold", m["id"], m["question"], "created " + c.date().isoformat()))
for r in rows[:40]:
    print(" | ".join(str(x) for x in r))
print(f"({len(rows)} markets created before cutoff)")
