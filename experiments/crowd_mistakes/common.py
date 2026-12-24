"""Shared helpers for the crowd-mistakes information tests (items 1 to 5)."""
import datetime as dt
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ZS = REPO / "experiments" / "zero_shot_background"
DATA = REPO / "training_data" / "simple_forecasting_v1" / "verification"
CACHE = REPO / "work" / "crowd_mistakes" / "cache"
UA = {"User-Agent": "consensus-building-research/0.1"}
DAY = 86400


def utc(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def jl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def questions():
    """Opaque id -> dataset input (no labels) plus split/family/event_key."""
    key = json.loads((ZS / "forecasts" / "key.json").read_text(encoding="utf-8"))
    by_key = {}
    for split in ("validation", "test"):
        for r in jl(DATA / f"{split}.jsonl"):
            by_key[r["event_key"]] = r["input"]
    return {qid: dict(by_key[v["event_key"]], split=v["split"], family=v["family"]) for qid, v in key.items()}


def fetch_json(url, name, headers=None):
    path = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:16] + "_" + name + ".json")
    if path.exists():
        body = path.read_bytes()
    else:
        req = urllib.request.Request(url, headers=dict(UA, **(headers or {})))
        body = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=40) as r:
                    body = r.read()
                break
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 500, 502, 503) and attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                return None
            except Exception:
                if attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                return None
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        time.sleep(0.2)
    try:
        return json.loads(body)
    except ValueError:
        return None
