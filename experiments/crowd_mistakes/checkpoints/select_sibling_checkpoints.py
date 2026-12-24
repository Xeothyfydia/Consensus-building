"""Fourth fresh set: state facts on new sibling markets (user chose this Dec 3 2026, before any teacher restart).

Pre-registered before any fact gathering or label lookup (Dec 3 2026). Same treatment, leak filter and blinded
forecasters as the third set (select_third_checkpoints.py); only the rows are new.
- Parent events: every Polymarket event (gamma "event") that holds a non-midterm, political dataset event from the
  multi-checkpoint dataset. Kalshi is left out.
- Rows: markets of those parent events that are not dataset events (any split), are closed and resolved to 0/1,
  traded at least $10k, and are not numeric (select_checkpoints_numeric.NUMERIC). One checkpoint per market: a day
  drawn at random (seed 11) among days whose daily Yes price (prices-history, interval=max, fidelity=1440) is between
  0.10 and 0.90, at least 1 day after the market opened and at least 7 days before it closed. Crowd = that daily price,
  observed at that point; as_of = next day 00:00 UTC.
- Caps: at most 4 markets per parent event and 20 per family (aim: about 80-120 rows), drawn at random (seed 11).
- Family, domain and split come from the parent's dataset event. The input reuses the timeline of the parent's latest
  dataset checkpoint with as_of on or before the row's as_of (none if there is no such checkpoint).
- Primary test: state facts vs crowd on all rows, Brier; passes if the difference is below zero and the 95% interval
  clustered by parent event excludes zero. Also reported: family-clustered interval; crowd 0.3-0.9 rows; by split; by
  family; result after dropping the 5 best rows; pooled with the three earlier sets.
Ids are s001... in random order. Labels go to sibling_labels_DO_NOT_PROMPT.json, read only by the scorer after the
forecasts are frozen.
Usage: python -X utf8 select_sibling_checkpoints.py CHECKPOINTS_JSONL
"""
import json
import random
import sys
import urllib.parse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common import DATA, fetch_json, jl, utc  # noqa: E402
from select_checkpoints_numeric import NUMERIC  # noqa: E402

DAY = 86400
cps = jl(sys.argv[1])
dataset_cids = {c["event_key"].split(":", 1)[1] for c in cps if c["event_key"].startswith("polymarket:")}
dataset_cids |= {r["event_key"].split(":", 1)[1] for f in ("train", "validation", "test")
                 for r in jl(DATA / f"{f}.jsonl") if r["event_key"].startswith("polymarket:")}
by_event = defaultdict(list)
for c in cps:
    by_event[c["event_key"]].append(c)
parents = sorted(k for k, v in by_event.items() if k.startswith("polymarket:") and v[0]["domain"] == "political"
                 and v[0]["family"] != "us-midterms-2026")


def gamma_event(cid):
    m = fetch_json("https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode(
        {"condition_ids": cid, "closed": "true"}), "pmarket") or fetch_json(
        "https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode({"condition_ids": cid}), "pmarket_open")
    if not m or not m[0].get("events"):
        return None
    return fetch_json(f"https://gamma-api.polymarket.com/events/{m[0]['events'][0]['id']}", "pevent")


groups = {}  # gamma event id -> (parent dataset event_key, markets)
for k, ev in zip(parents, ThreadPoolExecutor(8).map(lambda k: gamma_event(k.split(":", 1)[1]), parents)):
    if ev and ev.get("id") not in groups:
        groups[ev["id"]] = (k, ev.get("markets") or [])
print(len(parents), "parent dataset events;", len(groups), "gamma events", flush=True)


def resolved_yes_index(m):
    try:
        outs, prices = json.loads(m.get("outcomes") or "[]"), [float(x) for x in json.loads(m.get("outcomePrices") or "[]")]
    except (ValueError, TypeError):
        return None
    if not m.get("closed") or "Yes" not in outs or sorted(prices) != [0.0, 1.0]:
        return None
    return outs.index("Yes")


cand = []
for gid, (pk, mks) in sorted(groups.items()):
    for m in mks:
        q = m.get("question") or ""
        if m.get("conditionId") in dataset_cids or float(m.get("volumeNum") or 0) < 10000 or any(s in q for s in NUMERIC):
            continue
        yi = resolved_yes_index(m)
        toks = json.loads(m.get("clobTokenIds") or "[]")
        opened = m.get("startDate") or m.get("createdAt")
        closed = m.get("closedTime") or m.get("endDate")
        if yi is None or len(toks) <= yi or not opened or not closed:
            continue
        cand.append({"gid": gid, "parent": pk, "m": m, "yi": yi, "tok": toks[yi], "opened": utc(opened),
                     "closed": min(utc(closed), utc(m.get("endDate") or closed))})
print(len(cand), "resolved, unused, liquid, non-numeric sibling markets", flush=True)


def history(c):
    h = fetch_json("https://clob.polymarket.com/prices-history?" + urllib.parse.urlencode(
        {"market": c["tok"], "interval": "max", "fidelity": 1440}), "phist1440")
    lo, hi = c["opened"].timestamp() + DAY, c["closed"].timestamp() - 7 * DAY
    return [(int(x["t"]), float(x["p"])) for x in (h or {}).get("history", [])
            if lo <= int(x["t"]) <= hi and 0.10 <= float(x["p"]) <= 0.90]


with ThreadPoolExecutor(8) as ex:
    for c, pts in zip(cand, ex.map(history, cand)):
        c["pts"] = pts
cand = [c for c in cand if c["pts"]]
print(len(cand), "with at least one eligible day", flush=True)

rng = random.Random(11)
cand.sort(key=lambda c: c["m"]["conditionId"])
rng.shuffle(cand)
per_ev, per_fam, rows, labels = Counter(), Counter(), [], {}
for c in cand:
    p0 = by_event[c["parent"]][0]
    if per_ev[c["gid"]] >= 4 or per_fam[p0["family"]] >= 20:
        continue
    per_ev[c["gid"]] += 1
    per_fam[p0["family"]] += 1
    t, price = rng.choice(c["pts"])
    seen = datetime.fromtimestamp(t, timezone.utc)
    as_of = datetime(seen.year, seen.month, seen.day, tzinfo=timezone.utc) + timedelta(days=1)
    prev = [x for x in by_event[c["parent"]] if utc(x["as_of_utc"]) <= as_of]
    tl = ""
    if prev:
        src = max(prev, key=lambda x: utc(x["as_of_utc"]))["input"]
        if "Timeline (oldest first):" in src:
            tl = "Timeline (oldest first):" + src.split("Timeline (oldest first):", 1)[1].rsplit("\n\nAs of ", 1)[0]
    m = c["m"]
    crit = (m.get("description") or "").strip()
    inp = f"Question: {m['question'].strip()}\n\nResolution criteria: {crit}\n\n" + (tl + "\n\n" if tl else "") + \
          f"As of {as_of.date().isoformat()}, the crowd probability is {price:.3f}."
    ek = "polymarket:" + m["conditionId"]
    rows.append({"numeric": False, "checkpoint_id": f"{ek}@{as_of:%Y%m%d}", "event_key": ek, "parent_event": c["gid"],
                 "parent_dataset_event": c["parent"], "family": p0["family"], "domain": p0["domain"],
                 "split": p0["split"], "position": None, "of": None, "as_of_utc": as_of.isoformat(),
                 "crowd_probability": round(price, 4), "crowd_observed_at_utc": seen.isoformat(), "input": inp})
    labels[ek] = int(float(json.loads(m["outcomePrices"])[c["yi"]]) == 1.0)
rng.shuffle(rows)
key = {}
with open(HERE / "sibling_rows.jsonl", "w", encoding="utf-8") as out:
    for i, r in enumerate(rows, 1):
        r = {"id": f"s{i:03d}", **r}
        key[r["id"]] = {f: r[f] for f in ("checkpoint_id", "event_key", "parent_event", "split", "family", "domain")}
        out.write(json.dumps(r, ensure_ascii=False) + "\n")
(HERE / "sibling_checkpoint_key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
(HERE / "sibling_labels_DO_NOT_PROMPT.json").write_text(json.dumps(labels, indent=1), encoding="utf-8")
print(len(rows), "rows;", len({r["parent_event"] for r in rows}), "parent events;", Counter(r["family"] for r in rows),
      Counter(r["split"] for r in rows), "with timeline:", sum("Timeline (oldest" in r["input"] for r in rows))
