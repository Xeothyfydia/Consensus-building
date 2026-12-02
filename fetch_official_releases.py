"""Fetch dated official releases for multi-checkpoint timelines of central-bank and data-release events.

Each release becomes one row with its publication time (UTC), URL, sha256 of the raw page and the verbatim
sentences that carry news (decisions, votes, policy views, headline numbers). Nothing is rewritten.
The builder (build_multi_checkpoint_pilot.py) maps rows to events via official_sources.json and applies
the same visibility lag and leak filters as for Wikipedia entries.

Sources
  fed   federalreserve.gov: FOMC statements, FOMC minutes, Board members' speeches (cloud can reach it)
  bls   BLS news releases (CPI, PPI, Employment Situation, JOLTS) via Internet Archive snapshots of
        bls.gov/news.release/archives/, which keep the first-print numbers; dated by the file name
  bea   BEA Personal Income and Outlays (PCE) releases via Internet Archive snapshots
  bis   BIS central bankers' speeches (bis.org/review/rYYMMDDx.htm), every central bank; dated by posting day

Usage: python3 fetch_official_releases.py --source fed|bls|bea|bis [--since 2025-09-01] [--until 2026-11-15]
bls, bea and bis need a machine that reaches web.archive.org and bis.org (the JupyterLab server does).
--samples saves the first raw pages of each kind to work/multi_checkpoint/official_samples/ for parser checks.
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
import urllib.error
import urllib.parse
import urllib.request
import zlib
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
            except Exception as exc:
                if attempt == 3 or getattr(exc, 'code', None) in (403, 404, 410):
                    raise
                time.sleep(2 ** attempt)
        path.write_bytes(body)
        time.sleep(0.5)
    if body[:2] == b'\x1f\x8b':  # some archive captures come back gzip-compressed
        try:
            body = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(body)
        except zlib.error:
            pass
    return body


class NotFound(Exception):
    pass


def get_optional(url, name):
    """Like get, but a 404 is cached and returned as None instead of being retried."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:16] + '_' + name)
    if path.with_suffix('.404').exists():
        return None
    try:
        return get(url, name)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            path.with_suffix('.404').write_text('')
            return None
        raise


SAMPLES = None  # set by --samples


def sample(kind, url, raw, full=False):
    if SAMPLES is None:
        return
    SAMPLES.mkdir(parents=True, exist_ok=True)
    if len(list(SAMPLES.glob(kind + '_*'))) < 2:
        name = re.sub(r'[^A-Za-z0-9]+', '_', url.split('//', 1)[-1])[-80:]
        (SAMPLES / f'{kind}_{name}.html').write_bytes(raw if full else raw[:60000])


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
    out = [re.sub(r'^\(See (?:table|chart)s? [^)]*\)\s*', '', x) for x in out]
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


RATE_VIEW = re.compile(
    r'\b(policy rate|interest rates?|key (?:interest |policy )?rates?|Bank Rate|cash rate|Official Cash Rate|OCR|'
    r'Selic|repo rate|deposit facility rate|base rate|federal funds rate|target range|'
    r'rate (?:cut|increase|hike|reduction)s?|(?:cut|raise|hike|lower|hold|increase|reduce)\w* (?:the |our )?'
    r'(?:policy |interest )?rates?|monetary policy stance|policy stance|tighten\w*|restrictive|accommodative|'
    r'further (?:easing|tightening|increases|cuts))\b', re.I)


def wayback_list(prefix, since, until, url_regex=None):
    """Internet Archive captures under prefix (captured between since and until+60d), grouped by URL,
    earliest first. Some captures are error or bot-check pages, so callers try them in order.
    url_regex narrows the URLs on the server side; without it, old files that are re-captured often
    (e.g. 2019 releases in the same archive folder) can fill the row limit."""
    params = [('url', prefix + '*'), ('output', 'json'), ('fl', 'original,timestamp,statuscode'),
              ('filter', 'statuscode:200'), ('limit', 20000),
              ('from', since.strftime('%Y%m')), ('to', (until + dt.timedelta(days=60)).strftime('%Y%m'))]
    if url_regex:
        params.append(('filter', 'original:' + url_regex))
    q = urllib.parse.urlencode(params)
    rows = json.loads(get('https://web.archive.org/cdx/search/cdx?' + q, 'cdx_all.json') or b'[]')
    groups = {}
    for r in rows[1:] if rows else []:
        cap = dict(zip(rows[0], r))
        key = cap['original'].split('://', 1)[-1].replace('www.', '').split('?')[0]
        groups.setdefault(key, []).append(cap)
    return [sorted(g, key=lambda c: c['timestamp'])[:6] for g in groups.values()]


def first_good(captures, parse, kind):
    """Parse captures in order and return (url, raw, result) for the first that yields sentences."""
    last = None
    for cap in captures:
        try:
            url, raw = wayback_page(cap)
        except Exception:
            continue
        result = parse(raw.decode('utf-8', 'replace'), cap)
        if result and result['sentences']:
            sample(kind, url, raw)
            return url, raw, result
        last = (url, raw, result)
    if last:
        sample(kind + '_FAILED', last[0], last[1])
    return last


def wayback_page(capture):
    url = f"https://web.archive.org/web/{capture['timestamp']}id_/{capture['original']}"
    return url, get(url, 'wb_' + re.sub(r'[^A-Za-z0-9]+', '_', capture['original'])[-60:])


BLS_KINDS = {'cpi': ('Consumer Price Index', 8, 30), 'ppi': ('Producer Price Index', 8, 30),
             'empsit': ('Employment Situation', 8, 30), 'jolts': ('Job Openings and Labor Turnover', 10, 0)}
BLS_NEWS = re.compile(r'percent|unemployment rate|payroll employment|job openings|hires|separations', re.I)


def headline_sentences(text, start_pattern, keep, limit):
    """Sentences after the release heading that carry numbers, in page order."""
    text = ' '.join(re.sub(r'_{2,}|(?:\s\|)+\s', ' ', text).split())  # box-drawing in BLS plain-text releases
    m = re.search(start_pattern, text, re.I)
    if m:  # 'Both total nonfarm payroll employment ...': keep a leading 'Both'
        start = m.start() - 5 if text[max(0, m.start() - 5):m.start()].lower() == 'both ' else m.start()
        text = text[start:]
    out = []
    for s in split_sentences(text):
        if keep.search(s) and re.search(r'\d', s) and len(s.split()) <= 80:
            out.append(s)
        if len(out) >= limit:
            break
    return out


def bls(since, until):
    rows = []
    for kind, (name, hour, minute) in BLS_KINDS.items():
        years = '|'.join(str(y) for y in range(since.year, until.year + 1))
        for captures in wayback_list(f'www.bls.gov/news.release/archives/{kind}_', since, until,
                                     rf'.*/{kind}_\d{{4}}({years})\.htm'):
            m = re.search(rf'/{kind}_(\d{{2}})(\d{{2}})(\d{{4}})\.htm$', captures[0]['original'])
            if not m:
                continue
            released = dt.datetime(int(m.group(3)), int(m.group(1)), int(m.group(2)), hour, minute)
            if not since <= released.replace(tzinfo=dt.timezone.utc) <= until:
                continue

            def parse(page, cap):
                text = plain(page)
                title = re.search(rf'{name}[^.]*?(?:-|–|—)\s*([A-Z]+ \d{{4}})', text, re.I)
                period = title.group(1).title() if title else ''
                sents = headline_sentences(text, r'(?:The Consumer Price Index|The Producer Price Index|Total nonfarm|'
                                                 r'The number of job openings|Both the unemployment rate|'
                                                 r'The unemployment rate)', BLS_NEWS, 5)
                return {'period': period, 'sentences': sents}
            got = first_good(captures, parse, 'bls_' + kind)
            if not got:
                continue
            url, raw, res = got
            rows.append({'source': 'bls', 'kind': kind, 'title': f"{name} {res['period']}".strip(), 'url': url,
                         'published_at_utc': eastern_to_utc(released).isoformat(),
                         'sha256': hashlib.sha256(raw).hexdigest(),
                         'sentences': [f"BLS {name} release ({res['period'] or 'see source'}): {x}"
                                       for x in res['sentences']]})
    return rows


MONTH_DAY_YEAR = re.compile(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)'
                            r' (\d{1,2}), (20\d\d)\b')


EMBARGO = re.compile(r'EMBARGOED UNTIL RELEASE AT (\d{1,2}):(\d\d) ([ap])\.m\. E[DS]T,? \w+day,? '
                     r'(January|February|March|April|May|June|July|August|September|October|November|December) '
                     r'(\d{1,2}),? (20\d\d)', re.I)
PCE_PRICES = re.compile(r'PCE price index|price index for PCE', re.I)


def bea(since, until):
    rows = []
    for year in sorted({since.year, until.year}):
        for captures in wayback_list(f'www.bea.gov/news/{year}/personal-income-and-outlays', since, until):
            original = captures[0]['original']
            if '?' in original or original.endswith(('.pdf', '.xlsx')):
                continue

            def parse(page, cap):
                text = plain(page)
                m = EMBARGO.search(text)
                if not m:  # without the embargo line the release time is unknown; skip this capture
                    return None
                hour = int(m.group(1)) % 12 + (12 if m.group(3).lower() == 'p' else 0)
                released = dt.datetime.strptime(f'{m.group(5)} {m.group(4)} {m.group(6)}', '%d %B %Y').replace(
                    hour=hour, minute=int(m.group(2)))
                body = text[m.end():]
                first = headline_sentences(body, r'Personal income (?:increased|decreased|was)',
                                           re.compile(r'Personal income', re.I), 1)
                prices = [x for x in split_sentences(body) if PCE_PRICES.search(x) and re.search(r'\d', x)
                          and len(x.split()) <= 60][:4]
                return {'released': released, 'sentences': first + prices}
            got = first_good(captures, parse, 'bea_pio')
            if not got or not got[2]:
                continue
            url, raw, res = got
            if not since <= res['released'].replace(tzinfo=dt.timezone.utc) <= until:
                continue
            period = re.search(r'personal-income-and-outlays-([a-z]+)-(\d{4})', original)
            period = f'{period.group(1).title()} {period.group(2)}' if period else ''
            rows.append({'source': 'bea', 'kind': 'pce', 'title': f'Personal Income and Outlays {period}'.strip(),
                         'url': url, 'published_at_utc': eastern_to_utc(res['released']).isoformat(),
                         'sha256': hashlib.sha256(raw).hexdigest(),
                         'sentences': [f"BEA Personal Income and Outlays ({period or 'see source'}): {x}"
                                       for x in res['sentences']]})
    return rows


BIS_MONTH_DATE = re.compile(r'(\d{1,2}) (January|February|March|April|May|June|July|August|September|October|'
                            r'November|December) (20\d\d)')


def bis_row(url, raw, posted_day):
    page = raw.decode('utf-8', 'replace')
    meta = {k: html.unescape(v) for k, v in re.findall(r'<meta (?:name|property)="([^"]+)" content="([^"]*)"', page)}
    title = meta.get('citation_title') or plain(re.search(r'<title>(.*?)</title>', page, re.S).group(1)
                                                 if '<title>' in page else '').split(' | ')[0]
    speaker = meta.get('citation_author', '')
    byline = meta.get('description') or meta.get('og:description', '')
    # posting day, speech date in the byline and canonical slug date: take the latest, so an entry is never
    # dated before BIS published it
    dates = [posted_day] if posted_day else []
    for d, mo, y in BIS_MONTH_DATE.findall(byline):
        dates.append(dt.datetime.strptime(f'{d} {mo} {y}', '%d %B %Y'))
    canon = re.search(r'<link rel="canonical" href="([^"]*/(20\d{6})-[^"]*)"', page)
    if canon:
        dates.append(dt.datetime.strptime(canon.group(2), '%Y%m%d'))
    if not dates:
        return None
    posted = max(dates)
    paras = [plain(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', page, re.S)]
    body = ' '.join(x for x in paras if len(x.split()) >= 12 and not re.search(
        r'\bBIS\b|Bank for International Settlements|cookie', x))
    sents = [x for x in split_sentences(body) if RATE_VIEW.search(x) and len(x.split()) <= 70][:4]
    return {'source': 'bis', 'kind': 'speech', 'title': f'{title} ({byline})', 'speaker': speaker, 'url': url,
            'canonical': canon.group(1) if canon else url,
            'published_at_utc': (posted + dt.timedelta(hours=23, minutes=59)).replace(tzinfo=dt.timezone.utc).isoformat(),
            'sha256': hashlib.sha256(raw).hexdigest(), 'body_words': len(body.split()),
            'sentences': [f'{speaker or "Central bank speech"} ("{title[:80]}"): {x}' for x in sents]}


def bis_new_scheme_urls(since, until):
    """Speech pages under bis.org/speeches/YYYYMMDD-slug (the site moved to these in 2026), found via the
    sitemap and the central-bank speech listing pages."""
    found = set()

    def harvest(raw):
        for u in re.findall(r'(?:https://www\.bis\.org)?(/speeches/(20\d{6})-[a-z0-9-]+)(?!\.pdf)', raw.decode(
                'utf-8', 'replace')):
            d = dt.datetime.strptime(u[1], '%Y%m%d').replace(tzinfo=dt.timezone.utc)
            if since <= d <= until:
                found.add('https://www.bis.org' + u[0])
    queue, seen = ['https://www.bis.org/sitemap.xml'], set()
    while queue and len(seen) < 200:
        u = queue.pop(0)
        if u in seen:
            continue
        seen.add(u)
        try:
            raw = get_optional(u, 'bis_sitemap_' + re.sub(r'[^A-Za-z0-9]+', '_', u)[-40:])
        except Exception:
            raw = None
        if raw is None:
            continue
        sample('bis_sitemap', u, raw)
        harvest(raw)
        queue += [x for x in re.findall(r'<loc>(https://www\.bis\.org/[^<]*sitemap[^<]*)</loc>', raw.decode(
            'utf-8', 'replace')) if x not in seen]
    for listing in ('https://www.bis.org/cbspeeches', 'https://www.bis.org/speeches'):
        for page_no in range(0, 80):
            u = f'{listing}?page={page_no}'
            try:
                raw = get_optional(u, 'bis_list_' + re.sub(r'[^A-Za-z0-9]+', '_', u)[-40:])
            except Exception:
                raw = None
            if raw is None:
                break
            sample('bis_listing', u, raw, full=True)
            before = len(found)
            harvest(raw)
            if len(found) == before and page_no > 2:
                break
    return sorted(found)


def bis(since, until):
    rows = []
    day = since
    while day <= until:
        for letter in 'abcdefghijklmnopqrstuvwxyz':
            url = f"https://www.bis.org/review/r{day.strftime('%y%m%d')}{letter}.htm"
            raw = get_optional(url, 'bis_' + url.rsplit('/', 1)[-1])
            if raw is None:
                break
            sample('bis_full', url, raw, full=True)
            row = bis_row(url, raw, day.replace(tzinfo=None))
            if row:
                rows.append(row)
        day += dt.timedelta(days=1)
        if day.day == 1:
            print('bis', day.date(), len(rows), 'speeches so far', flush=True)
    known = {r['canonical'].split('://', 1)[-1] for r in rows}
    new = [u for u in bis_new_scheme_urls(since, until) if u.split('://', 1)[-1] not in known]
    print('bis new-scheme speech pages found:', len(new), flush=True)
    for url in new:
        try:
            raw = get_optional(url, 'bis_' + url.rsplit('/', 1)[-1][:60])
        except Exception:
            continue
        if raw is None:
            continue
        sample('bis_new', url, raw, full=True)
        row = bis_row(url, raw, None)
        if row:
            rows.append(row)
    return rows


SOURCES = {'fed': fed, 'bls': bls, 'bea': bea, 'bis': bis}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True, choices=sorted(SOURCES))
    ap.add_argument('--since', default='2025-09-01')
    ap.add_argument('--until', default='2026-11-15')
    ap.add_argument('--samples', action='store_true')
    args = ap.parse_args()
    global SAMPLES
    if args.samples:
        SAMPLES = ROOT / 'work/multi_checkpoint/official_samples'
    since = dt.datetime.fromisoformat(args.since).replace(tzinfo=dt.timezone.utc)
    until = dt.datetime.fromisoformat(args.until).replace(tzinfo=dt.timezone.utc)
    fn = SOURCES[args.source]
    rows = fn(since) if fn is fed else fn(since, until)
    rows.sort(key=lambda r: r['published_at_utc'])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{args.source}.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
    kinds = {}
    for r in rows:
        kinds[r['kind']] = kinds.get(r['kind'], 0) + 1
    print(args.source, len(rows), 'releases', kinds, sum(len(r['sentences']) for r in rows), 'sentences')


if __name__ == '__main__':
    main()
