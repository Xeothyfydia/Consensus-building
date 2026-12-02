"""Fetch dated official releases for multi-checkpoint timelines of central-bank and data-release events.

Each release becomes one row with its publication time (UTC), URL, sha256 of the raw page and the verbatim
sentences that carry news (decisions, votes, policy views, headline numbers). Nothing is rewritten.
The builder (build_multi_checkpoint_pilot.py) maps rows to events via official_sources.json and applies
the same visibility lag and leak filters as for Wikipedia entries.

Sources
  fed   federalreserve.gov: FOMC statements, FOMC minutes, Board members' speeches

Usage: python3 fetch_official_releases.py --source fed [--since 2025-09-01]
Raw pages are cached under work/multi_checkpoint/official_cache/ (gitignored).
Output: training_data/multi_checkpoint_v1/official/<source>.jsonl
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / 'work/multi_checkpoint/official_cache'
OUT = ROOT / 'training_data/multi_checkpoint_v1/official'
UA = {'User-Agent': 'Mozilla/5.0 (consensus-building research)'}

POLICY_VIEW = re.compile(
    r'\b(policy rate|federal funds rate|target range|rate (?:cut|increase|hike|reduction)s?|'
    r'(?:raise|raising|lower|lowering|cut|cutting|hike|hiking|hold|holding|increase|increasing|reduce|reducing) '
    r'(?:the |our |its )?(?:policy |interest )?rates?|tighten\w*|eas(?:e|ing) policy|restrictive|accommodative|'
    r'stance of (?:monetary )?policy|policy stance|further (?:adjustments|firming|tightening|increases))\b', re.I)
# speeches cover many topics; keep only sentences about the speaker's or the Committee's rate view
SPEECH_VIEW = re.compile(r'\b(policy rate|federal funds rate|target range|rate (?:cut|increase|hike|reduction)s?|'
                         r'policy stance|stance of (?:monetary )?policy|(?:sufficiently |modestly |somewhat )?restrictive|'
                         r'accommodative|neutral rate)\b', re.I)


def get(url, name):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:16] + '_' + name)
    if path.exists():
        body = path.read_bytes()
    else:
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                    body = r.read()
                break
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        path.write_bytes(body)
        time.sleep(0.5)
    return body


def plain(fragment):
    text = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', fragment, flags=re.S | re.I)
    text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
    return ' '.join(text.split())


ABBREV_END = re.compile(r'(?:\b(?:U\.S|Jr|Sr|St|Dr|Mr|Mrs|Ms|No|Gov|Inc|Co|vs|e\.g|i\.e)|\b[A-Z])\.$')


def split_sentences(text):
    out = []
    for part in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"(“])', text):
        if out and ABBREV_END.search(out[-1]):
            out[-1] += ' ' + part
        else:
            out.append(part)
    return [s for s in out if len(s.split()) >= 6]


def paragraphs(page, start_marker='id="article"'):
    i = page.find(start_marker)
    body = page[i:] if i >= 0 else page
    end = re.search(r'For media inquiries|Implementation Note issued|<footer|id="lastUpdate"', body)
    body = body[:end.start()] if end else body
    return [plain(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S)]


def eastern_to_utc(local):
    """US Eastern wall time to UTC (DST from the second Sunday of March to the first Sunday of November).
    Written out so the script also runs on Python 3.8, which has no zoneinfo."""
    def sunday(year, month, n):
        d = dt.datetime(year, month, 1)
        d += dt.timedelta(days=(6 - d.weekday()) % 7)
        return d + dt.timedelta(weeks=n - 1)
    start = sunday(local.year, 3, 2).replace(hour=2)
    end = sunday(local.year, 11, 1).replace(hour=2)
    offset = 4 if start <= local < end else 5
    return (local + dt.timedelta(hours=offset)).replace(tzinfo=dt.timezone.utc)


def fed_time(d):
    try:
        local = dt.datetime.strptime(d, '%m/%d/%Y %I:%M:%S %p')
    except ValueError:
        local = dt.datetime.strptime(d.split()[0], '%m/%d/%Y').replace(hour=23, minute=59)  # no time: end of day
    return eastern_to_utc(local)


def fed(since):
    base = 'https://www.federalreserve.gov'
    press = json.loads(get(base + '/json/ne-press.json', 'fed_press.json').decode('utf-8-sig'))
    speeches = json.loads(get(base + '/json/ne-speeches.json', 'fed_speeches.json').decode('utf-8-sig'))
    rows = []
    for x in press:
        if x.get('pt') != 'Monetary Policy' or 'd' not in x:
            continue
        t = fed_time(x['d'])
        title = html.unescape(x['t'])
        if t < since:
            continue
        if title.startswith('Federal Reserve issues FOMC statement'):
            kind = 'fomc_statement'
        elif title.startswith('Minutes of the Federal Open Market Committee'):
            kind = 'fomc_minutes'
        else:
            continue
        url = base + x['l']
        raw = get(url, 'fed_' + x['l'].rsplit('/', 1)[-1])
        page = raw.decode('utf-8', 'replace')
        if kind == 'fomc_statement':
            paras = [p for p in paragraphs(page) if len(p.split()) >= 8 and not p.startswith('For release')]
            sents = [s for p in paras for s in split_sentences(p)]
            lead = 'FOMC statement: '
        else:
            # minutes pages link to the full minutes; keep the policy-action and outlook sentences
            m = re.search(r'href="(/monetarypolicy/fomcminutes\d+\.htm)"', page)
            if m:
                raw = get(base + m.group(1), 'fed_' + m.group(1).rsplit('/', 1)[-1])
                page = raw.decode('utf-8', 'replace')
            text = ' '.join(paragraphs(page))
            sents = [s for s in split_sentences(text) if POLICY_VIEW.search(s) and re.search(
                r'\b(participants|members|Committee)\b', s)][:8]
            lead = 'FOMC minutes: '
        rows.append({'source': 'fed', 'kind': kind, 'title': title, 'url': url, 'published_at_utc': t.isoformat(),
                     'sha256': hashlib.sha256(raw).hexdigest(), 'sentences': [lead + s for s in sents]})
    for x in speeches:
        if 'd' not in x:
            continue
        t = fed_time(x['d'])
        if t < since:
            continue
        url = base + x['l']
        raw = get(url, 'fed_' + x['l'].rsplit('/', 1)[-1])
        text = ' '.join(paragraphs(raw.decode('utf-8', 'replace')))
        sents = [s for s in split_sentences(text) if SPEECH_VIEW.search(s) and len(s.split()) <= 70][:3]
        speaker = html.unescape(x.get('s', '')).strip()
        rows.append({'source': 'fed', 'kind': 'board_speech', 'title': html.unescape(x['t']), 'speaker': speaker,
                     'url': url, 'published_at_utc': t.isoformat(), 'sha256': hashlib.sha256(raw).hexdigest(),
                     'sentences': [f'{speaker}, speech "{html.unescape(x["t"])}": {s}' for s in sents]})
    return rows


SOURCES = {'fed': fed}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True, choices=sorted(SOURCES))
    ap.add_argument('--since', default='2025-09-01')
    args = ap.parse_args()
    since = dt.datetime.fromisoformat(args.since).replace(tzinfo=dt.timezone.utc)
    rows = sorted(SOURCES[args.source](since), key=lambda r: r['published_at_utc'])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{args.source}.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
    kinds = {}
    for r in rows:
        kinds[r['kind']] = kinds.get(r['kind'], 0) + 1
    print(args.source, len(rows), 'releases', kinds, sum(len(r['sentences']) for r in rows), 'sentences')


if __name__ == '__main__':
    main()
