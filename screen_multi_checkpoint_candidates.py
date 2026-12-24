"""Screen verified single-cutoff events for multi-checkpoint use.

For each verified event with a Kalshi, Polymarket or Manifold crowd source, fetch the
daily crowd price series and report whether the event can carry at least three
rule-placed checkpoints (see training_data/multi_checkpoint_v1/DESIGN.md).

No outcome label is read or written. Raw API responses are cached under
work/multi_checkpoint/price_cache/ (gitignored) with sha256 in the output.

Usage: python screen_multi_checkpoint_candidates.py [--split train] [--limit N]
"""
import argparse
import datetime as dt
import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VER = ROOT / 'training_data/simple_forecasting_v1/verification'
OUT_DIR = ROOT / 'training_data/multi_checkpoint_v1'
CACHE = ROOT / 'work/multi_checkpoint/price_cache'
KALSHI = 'https://api.elections.kalshi.com/trade-api/v2'
UA = {'User-Agent': 'consensus-building-research/0.1'}

FRACTIONS = (0.1, 0.3, 0.5, 0.7, 0.9)
MAX_LOOKBACK_DAYS = 180
MIN_GAP_DAYS = 7
MIN_CHECKPOINTS = 3
MAX_PRICE_AGE_DAYS = 7
MAX_SPREAD = 0.10
DAY = 86400


def utc(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(dt.timezone.utc)


def fetch_json(url, name):
    """Fetch with a simple on-disk cache; returns (obj, sha256)."""
    path = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:16] + '_' + name + '.json')
    if path.exists():
        body = path.read_bytes()
    else:
        req = urllib.request.Request(url, headers=UA)
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    body = r.read()
                break
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 500, 502, 503) and attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                return None, None
            except Exception:
                if attempt < 3:
                    time.sleep(2 ** attempt)
                    continue
                return None, None
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        time.sleep(0.25)
    try:
        return json.loads(body), hashlib.sha256(body).hexdigest()
    except ValueError:
        return None, None


def kalshi_series(ticker, start, end):
    m, _ = fetch_json(f'{KALSHI}/markets/{ticker}', 'kmarket')
    if not m or 'market' not in m:  # settled markets move to the historical endpoints
        m, _ = fetch_json(f'{KALSHI}/historical/markets/{ticker}', 'khmarket')
    if not m or 'market' not in m:
        return None, None, 'market_not_found'
    market = m['market']
    e, _ = fetch_json(f"{KALSHI}/events/{market['event_ticker']}", 'kevent')
    series = (e or {}).get('event', {}).get('series_ticker')
    if not series:
        return None, None, 'series_not_found'
    opened = utc(market.get('open_time') or market['created_time'])
    points, hashes = [], []
    lo = int(max(start, opened).timestamp())
    hi = int(end.timestamp())
    while lo < hi:
        chunk_hi = min(hi, lo + 120 * DAY)
        q = urllib.parse.urlencode({'start_ts': lo, 'end_ts': chunk_hi, 'period_interval': 1440})
        obj, h = fetch_json(f'{KALSHI}/series/{series}/markets/{ticker}/candlesticks?{q}', 'kcandles')
        if obj is None or not obj.get('candlesticks'):
            obj, h = fetch_json(f'{KALSHI}/historical/markets/{ticker}/candlesticks?{q}', 'khcandles')
        hashes.append(h)
        for c in (obj or {}).get('candlesticks', []):
            # live endpoint uses *_dollars keys; historical endpoint uses plain keys
            bid = (c.get('yes_bid') or {}).get('close_dollars', (c.get('yes_bid') or {}).get('close'))
            ask = (c.get('yes_ask') or {}).get('close_dollars', (c.get('yes_ask') or {}).get('close'))
            if bid is None or ask is None:
                continue
            bid, ask = float(bid), float(ask)
            if not (0 <= bid <= ask <= 1):
                continue
            points.append({'t': c['end_period_ts'], 'p': round((bid + ask) / 2, 4), 'spread': round(ask - bid, 4),
                           'volume': float(c.get('volume_fp') or c.get('volume') or 0)})
        lo = chunk_hi
    return opened, points, None


def polymarket_series(condition_id, start, end):
    obj, _ = fetch_json('https://gamma-api.polymarket.com/markets?' +
                        urllib.parse.urlencode({'condition_ids': condition_id, 'closed': 'true'}), 'pmarket')
    if not obj:
        obj, _ = fetch_json('https://gamma-api.polymarket.com/markets?' +
                            urllib.parse.urlencode({'condition_ids': condition_id}), 'pmarket_open')
    if not obj:
        return None, None, 'market_not_found'
    market = obj[0]
    tokens = json.loads(market.get('clobTokenIds') or '[]')
    outcomes = json.loads(market.get('outcomes') or '[]')
    if not tokens:
        return None, None, 'no_clob_tokens'
    yes = tokens[outcomes.index('Yes')] if 'Yes' in outcomes else tokens[0]
    opened = utc(market.get('startDate') or market.get('createdAt'))
    # startTs/endTs ranges over a few weeks are rejected, so take the full daily history and filter.
    q = urllib.parse.urlencode({'market': yes, 'interval': 'max', 'fidelity': 1440})
    hist, _ = fetch_json(f'https://clob.polymarket.com/prices-history?{q}', 'phist')
    points = [{'t': int(x['t']), 'p': float(x['p']), 'spread': None, 'volume': None}
              for x in (hist or {}).get('history', [])
              if start.timestamp() <= int(x['t']) <= end.timestamp()]
    return opened, points, None


def manifold_series(market_id, start, end):
    m, _ = fetch_json(f'https://api.manifold.markets/v0/market/{market_id}', 'mmarket')
    if not m or 'createdTime' not in m:
        return None, None, 'market_not_found'
    opened = dt.datetime.fromtimestamp(m['createdTime'] / 1000, dt.timezone.utc)
    bets, before = [], None
    for _ in range(20):
        q = {'contractId': market_id, 'limit': 1000}
        if before:
            q['before'] = before
        page, _ = fetch_json('https://api.manifold.markets/v0/bets?' + urllib.parse.urlencode(q), 'mbets')
        if not page:
            break
        bets.extend(page)
        if len(page) < 1000:
            break
        before = page[-1]['id']
    daily = {}
    for b in sorted(bets, key=lambda b: b.get('createdTime', 0)):
        if b.get('limitProb') is not None and not b.get('fills'):
            continue
        p = b.get('probAfter')
        if p is None:
            continue
        day_end = (int(b['createdTime'] / 1000) // DAY + 1) * DAY
        daily[day_end] = p
    points = [{'t': t, 'p': round(p, 4), 'spread': None, 'volume': None} for t, p in sorted(daily.items())
              if start.timestamp() <= t <= end.timestamp()]
    return opened, points, None


def place_checkpoints(window_start, window_end, points):
    """Fixed-fraction checkpoints, snapped to 00:00 UTC, each needing a usable price."""
    span = (window_end - window_start).total_seconds()
    chosen = []
    for f in FRACTIONS:
        t = window_start + dt.timedelta(seconds=span * f)
        t = t.replace(hour=0, minute=0, second=0, microsecond=0)
        if chosen and (t - chosen[-1]['as_of']).days < MIN_GAP_DAYS:
            continue
        usable = [p for p in points if p['t'] <= t.timestamp()
                  and t.timestamp() - p['t'] <= MAX_PRICE_AGE_DAYS * DAY
                  and (p['spread'] is None or p['spread'] <= MAX_SPREAD)]
        if not usable:
            continue
        last = usable[-1]
        chosen.append({'as_of': t, 'crowd': last['p'],
                       'crowd_observed_at': dt.datetime.fromtimestamp(last['t'], dt.timezone.utc)})
    return chosen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--split', default='train', choices=['train', 'validation', 'test'])
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()
    reviews = {r['event_key']: r for r in json.load(open(VER / 'event_reviews_DO_NOT_PROMPT.json'))}
    rows = [json.loads(l) for l in open(VER / f'{args.split}.jsonl')]
    rows = [r for r in rows if r['input']['crowd_source'] in ('kalshi', 'polymarket', 'manifold')]
    if args.limit:
        rows = rows[:args.limit]
    out = []
    for i, r in enumerate(rows):
        key = r['event_key']
        src, ident = key.split(':', 1)
        bound = utc(reviews[key]['forecast_stop_exclusive_utc'])
        window_end = bound - dt.timedelta(days=1)
        earliest = bound - dt.timedelta(days=MAX_LOOKBACK_DAYS)
        fn = {'kalshi': kalshi_series, 'polymarket': polymarket_series, 'manifold': manifold_series}[src]
        try:
            opened, points, err = fn(ident, earliest, window_end)
        except Exception as exc:  # keep screening; record the failure
            opened, points, err = None, None, f'error:{type(exc).__name__}'
        rec = {'event_key': key, 'family': r['family'], 'split': args.split, 'source': src,
               'question': r['input']['question'], 'decisive_bound_utc': bound.isoformat(), 'error': err}
        if not err:
            window_start = max(opened, earliest)
            cps = place_checkpoints(window_start, window_end, points)
            rec.update(market_open_utc=opened.isoformat(), window_start_utc=window_start.isoformat(),
                       window_days=round((window_end - window_start).total_seconds() / DAY, 1),
                       daily_prices_in_window=len(points),
                       checkpoints=[{'as_of_utc': c['as_of'].isoformat(), 'crowd_probability': c['crowd'],
                                     'crowd_observed_at_utc': c['crowd_observed_at'].isoformat()} for c in cps],
                       eligible=len(cps) >= MIN_CHECKPOINTS and (window_end - window_start).days >= 42)
        out.append(rec)
        print(f"{i+1}/{len(rows)} {key[:40]} {err or rec['window_days']} cps={len(rec.get('checkpoints', []))}",
              flush=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f'candidate_screen_{args.split}.json'
    summary = {'split': args.split, 'screened': len(out), 'eligible': sum(1 for o in out if o.get('eligible')),
               'errors': sum(1 for o in out if o['error']),
               'rules': {'fractions': FRACTIONS, 'max_lookback_days': MAX_LOOKBACK_DAYS, 'min_gap_days': MIN_GAP_DAYS,
                         'min_checkpoints': MIN_CHECKPOINTS, 'min_window_days': 42,
                         'max_price_age_days': MAX_PRICE_AGE_DAYS, 'max_spread_kalshi': MAX_SPREAD},
               'events': out}
    path.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'events'}))


if __name__ == '__main__':
    main()
