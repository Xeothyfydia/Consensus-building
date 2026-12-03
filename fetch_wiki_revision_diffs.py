"""Pull daily Wikipedia revision diffs for multi-checkpoint timelines.

Runs where Wikipedia is reachable (not the cloud session). Stdlib only.

For each anchor article of each event, this takes the last revision of every UTC day
in the event window (plus the last revision before the window as a baseline), converts
each to rough plain-text sentences, and records the sentences added since the previous
kept revision. Full revision text is not stored: every kept revision is identified by
its oldid, timestamp and sha256 of the raw wikitext, so it can be re-fetched and checked.

Output (one JSON object per kept revision):
  work/multi_checkpoint/wiki_diffs/<event-slug>.jsonl

Usage:
  python fetch_wiki_revision_diffs.py --anchors training_data/multi_checkpoint_v1/pilot_anchors.json
"""
import argparse
import datetime as dt
import gzip
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = 'https://en.wikipedia.org/w/api.php'
UA = {'User-Agent': 'ConsensusBuildingResearch/0.1 (academic forecasting dataset; low volume)'}
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'work/multi_checkpoint/wiki_diffs'  # --out overrides
PAUSE = 1.0  # seconds between requests; Wikimedia asks for serial, modest traffic


def api(params):
    params = dict(params, format='json', formatversion=2, maxlag=5)
    url = API + '?' + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                obj = json.loads(r.read())
            time.sleep(PAUSE)
            if 'error' in obj and obj['error'].get('code') == 'maxlag':
                time.sleep(10)
                continue
            return obj
        except Exception:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError('Wikipedia API failed: ' + url)


def mw_time(t):
    """MediaWiki wants UTC timestamps like 2026-05-14T23:50:23Z."""
    return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


_REVS = {}


def revisions(title, start, end):
    """All revision metadata for title with timestamps in [start, end], oldest first (memoized)."""
    if (title, start, end) not in _REVS:
        _REVS[(title, start, end)] = _revisions(title, start, end)
    return _REVS[(title, start, end)]


def _revisions(title, start, end):
    out, cont = [], {}
    while True:
        obj = api(dict({'action': 'query', 'prop': 'revisions', 'titles': title, 'rvprop': 'ids|timestamp|size',
                        'rvlimit': 500, 'rvdir': 'newer', 'rvstart': mw_time(start), 'rvend': mw_time(end),
                        'redirects': 1}, **cont))
        page = obj['query']['pages'][0]
        if page.get('missing'):
            return None, []
        out.extend(page.get('revisions', []))
        if 'continue' not in obj:
            return page['title'], out
        cont = obj['continue']


def revision_before(title, t):
    obj = api({'action': 'query', 'prop': 'revisions', 'titles': title, 'rvprop': 'ids|timestamp|size',
               'rvlimit': 1, 'rvdir': 'older', 'rvstart': mw_time(t), 'redirects': 1})
    revs = obj['query']['pages'][0].get('revisions', [])
    return revs[0] if revs else None


CACHE = ROOT / 'work/multi_checkpoint/wikitext_cache'  # gzip per revision; many events share anchors


def cache_path(revid):
    return CACHE / str(revid % 1000) / f'{revid}.wikitext.gz'


def wikitexts(revids, batch=20):
    """Raw wikitext for many revisions: disk cache first, then batch revisions per request."""
    out = {}
    for rid in revids:
        path = cache_path(rid)
        if path.exists():
            out[rid] = gzip.decompress(path.read_bytes()).decode('utf-8')
    missing = [r for r in revids if r not in out]
    for i in range(0, len(missing), batch):
        chunk = missing[i:i + batch]
        obj = api({'action': 'query', 'prop': 'revisions', 'revids': '|'.join(map(str, chunk)),
                   'rvprop': 'ids|content', 'rvslots': 'main'})
        for page in obj['query']['pages']:
            for rev in page.get('revisions', []):
                content = rev.get('slots', {}).get('main', {}).get('content')
                if content is not None:  # hidden/suppressed revisions have no content
                    out[rev['revid']] = content
        for rid in chunk:  # anything the batch skipped (size limits) is fetched alone
            if rid not in out:
                out[rid] = wikitext(rid)
            path = cache_path(rid)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(gzip.compress(out[rid].encode('utf-8')))
    return out


def wikitext(revid):
    obj = api({'action': 'query', 'prop': 'revisions', 'revids': revid, 'rvprop': 'ids|timestamp|content',
               'rvslots': 'main'})
    try:
        rev = obj['query']['pages'][0]['revisions'][0]
        return rev['slots']['main']['content']
    except (KeyError, IndexError):
        return ''  # deleted or suppressed revision: treat as empty rather than stopping the run


REF = re.compile(r'<ref[^>/]*/>|<ref[^>]*>.*?</ref>', re.S | re.I)
COMMENT = re.compile(r'<!--.*?-->', re.S)
TAG = re.compile(r'<[^>]+>')
LINK = re.compile(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]')
EXT = re.compile(r'\[https?://\S+\s*([^\]]*)\]')
FMT = re.compile(r"'{2,}")


RATING = re.compile(r'\{\{\s*(?:USRaceRating\s*\|\s*)?(Solid|Safe|Likely|Lean|Tilt|Tossup|Toss-up)'
                    r'(?:\s*\|\s*|\s+)?([RDI]|[A-Za-z]+)?\s*(\|\s*flip\s*\)?\s*)?(?:\|[^{}]*)?\}\}', re.I)


def keep_ratings(text):
    """{{Tossup}}, {{Lean|R}}, {{Safe R}} and {{USRaceRating|Lean|D|flip}} become 'Tossup', 'Lean R', 'Lean D (flip)'."""
    def repl(m):
        out = m.group(1).title()
        if m.group(2) and m.group(2).lower() != 'flip':
            out += ' ' + m.group(2)
        if m.group(3) or (m.group(2) or '').lower() == 'flip':
            out += ' (flip)'
        return out
    return RATING.sub(repl, text)


ABBREV_END = re.compile(r'(?:\b(?:U\.S|U\.K|U\.N|D\.C|Jr|Sr|St|Gov|Lt|Sen|Rep|Reps|Dr|Mr|Mrs|Ms|Inc|Corp|Co|Ltd|No|Gen|Col|Capt|Rev|vs|Mt|Ft|Pres|Dept|Ave|Jan|Feb|Mar|Apr|Aug|Sept|Sep|Oct|Nov|Dec)'
                        r'|\b[A-Z])\.$')


def split_sentences(line):
    """Split on sentence ends, but not after abbreviations such as 'U.S.' or 'Jr.' or initials."""
    out = []
    for part in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"(])', line):
        if out and ABBREV_END.search(out[-1]):
            out[-1] += ' ' + part
        else:
            out.append(part)
    return out


def strip_templates(text):
    out, depth, i = [], 0, 0
    while i < len(text):
        if text.startswith('{{', i):
            depth += 1
            i += 2
        elif text.startswith('}}', i) and depth:
            depth -= 1
            i += 2
        else:
            if not depth:
                out.append(text[i])
            i += 1
    return ''.join(out)


def clean_inline(line):
    line = LINK.sub(r'\1', line)
    line = EXT.sub(r'\1', line)
    line = line.replace('&nbsp;', ' ').replace('&ndash;', '–').replace('&amp;', '&')
    return ' '.join(FMT.sub('', TAG.sub('', line)).split())


CELL_ATTR = re.compile(r'^\s*(?:[a-z-]+\s*=\s*("[^"]*"|\S+)\s*)+\|(?!\|)(.*)$', re.S | re.I)


def table_rows(lines):
    """Flatten wikitable rows. Data rows are paired with the header row when the cell counts match,
    e.g. 'Poll source: Emerson College, Date: May 1-3, 2026, Barrett: 45%, Smith: 42%'."""
    rows, cells, header, is_header = [], [], None, False

    def flush():
        nonlocal header
        if not cells:
            return
        if is_header and header is None:
            header = cells[:]
            return
        if header and len(header) == len(cells):
            rows.append(', '.join(f'{h}: {c}' for h, c in zip(header, cells) if c and h))
        else:  # drop one-letter marker cells such as debate attendance (P/A/N)
            rows.append('; '.join(c for c in cells if len(c) > 1))

    for line in lines:
        if line.startswith('|-') or line.startswith('|}'):
            flush()
            cells, is_header = [], False
            continue
        if line.startswith(('|+', '{|')):
            continue
        if line.startswith(('|', '!')):
            is_header = is_header or line.startswith('!')
            for cell in re.split(r'\|\||!!', line[1:]):
                m = CELL_ATTR.match(cell)
                if m:
                    cell = m.group(2)  # drop cell attributes like style="..."|
                cells.append(clean_inline(cell))
        elif cells:
            cells[-1] = (cells[-1] + ' ' + clean_inline(line)).strip()
    flush()
    return [r for r in rows if len(re.findall(r'[A-Za-z]{2,}', r)) >= 3]


def sentences(raw, section=None):
    """Rough plain-text sentences and table rows with their heading path. Templates are dropped.

    section: keep only text under a heading whose title contains this string, including its subsections.
    """
    text = COMMENT.sub('', raw)
    text = REF.sub('', text)
    text = strip_templates(keep_ratings(text))
    stack, result, in_table, table = [], [], False, []

    def path():
        return ' > '.join(t for _, t in stack)

    sec_re = re.compile(r'\b' + re.escape(section) + r'\b', re.I) if section else None

    def wanted():  # word-boundary match, so 'District 1' does not match 'District 12'
        return not section or any(sec_re.search(t) for _, t in stack)

    for line in text.split('\n'):
        if in_table:
            table.append(line.strip())
            if line.strip().startswith('|}'):
                in_table = False
                if wanted():
                    result.extend((path(), 'Table row: ' + r) for r in table_rows(table))
                table = []
            continue
        if line.strip().startswith('{|'):
            in_table, table = True, [line.strip()]
            continue
        h = re.match(r'^(=+)\s*(.*?)\s*\1\s*$', line)
        if h:
            level = len(h.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, h.group(2)))
            continue
        if not wanted():
            continue
        line = line.lstrip('*#:; ').strip()
        if not line or line.startswith(('[[File:', '[[Image:', '[[Category:', '|', '!')):
            continue
        line = clean_inline(line)
        for s in split_sentences(line):
            s = ' '.join(s.split())
            if len(s) >= 25:
                result.append((path(), s))
    return result


def daily_last(revs):
    by_day = {}
    for r in revs:
        by_day[r['timestamp'][:10]] = r
    return [by_day[d] for d in sorted(by_day)]


SCREEN = ROOT / 'work/multi_checkpoint/wiki_screen_failed'


def resolve(anchor):
    if not anchor.get('title') and anchor.get('from_revid'):
        info = api({'action': 'query', 'revids': anchor['from_revid'], 'prop': 'info'})
        anchor['title'] = info['query']['pages'][0]['title']
    if not anchor.get('title') and anchor.get('search'):
        hits = api({'action': 'query', 'list': 'search', 'srsearch': anchor['search'], 'srlimit': 1})
        hits = hits['query']['search']
        anchor['title'] = hits[0]['title'] if hits else None
        anchor['resolved_by_search'] = True
    return anchor.get('title')


def screen_days(ev, start, end):
    """Days (UTC) on which any anchor page grew, before the middle checkpoint."""
    cps = sorted(c['as_of_utc'] for c in ev['checkpoints'])
    mid = dt.datetime.fromisoformat(cps[len(cps) // 2])
    days = set()
    for anchor in ev['anchors']:
        try:
            title = resolve(anchor)
            if not title:
                continue
            _, revs = revisions(title, start, end)
            base = revision_before(title, start)
            prev = base['size'] if base else 0
            for r in revs:
                t = dt.datetime.fromisoformat(r['timestamp'].replace('Z', '+00:00'))
                if t < mid and r.get('size', 0) > prev:
                    days.add(r['timestamp'][:10])
                prev = r.get('size', prev)
        except Exception as exc:
            print('screen failed for an anchor:', type(exc).__name__, exc, flush=True)
    return len(days)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--anchors', required=True)
    ap.add_argument('--only', default='')
    ap.add_argument('--out', default='', help='output folder (default work/multi_checkpoint/wiki_diffs)')
    ap.add_argument('--min-edit-days', type=int, default=0,
                    help='screen first: skip events whose anchor pages grew on fewer than this many days before '
                         'the middle checkpoint (5 days kept 93%% of usable events in the Dec 3 2026 build)')
    args = ap.parse_args()
    global OUT
    if args.out:
        OUT = ROOT / args.out
    spec = json.load(open(args.anchors))
    OUT.mkdir(parents=True, exist_ok=True)
    for ev in spec['events']:
        if args.only and args.only not in ev['event_key']:
            continue
        slug = re.sub(r'[^A-Za-z0-9]+', '_', ev['event_key'])[:80]
        path = OUT / f'{slug}.jsonl'
        if path.exists():
            print('skip (done)', ev['event_key'])
            continue
        start = dt.datetime.fromisoformat(ev['window_start_utc']) - dt.timedelta(days=1)
        end = dt.datetime.fromisoformat(ev['decisive_bound_utc'])
        if not ev.get('anchors'):
            continue
        if args.min_edit_days and ev.get('checkpoints'):
            days = screen_days(ev, start, end)
            if days < args.min_edit_days:
                SCREEN.mkdir(parents=True, exist_ok=True)
                (SCREEN / f'{slug}.json').write_text(json.dumps({'event_key': ev['event_key'], 'edit_days': days,
                                                                 'min_edit_days': args.min_edit_days}) + '\n')
                print('screened out', ev['event_key'][:40], 'edit days', days, flush=True)
                continue
        rows = []
        for anchor in ev['anchors']:
          try:
              resolve(anchor)
              if not anchor.get('title'):
                  rows.append({'event_key': ev['event_key'], 'anchor': anchor, 'error': 'unresolved_anchor'})
                  continue
              title, revs = revisions(anchor['title'], start, end)
              if title is None:
                  rows.append({'event_key': ev['event_key'], 'title': anchor['title'], 'error': 'missing_page'})
                  continue
              base = revision_before(title, start)
              kept = ([base] if base else []) + daily_last(revs)
              prev = set()
              texts = wikitexts([r['revid'] for r in kept])
              for i, r in enumerate(kept):
                  raw = texts[r['revid']]
                  sents = sentences(raw, anchor.get('section'))
                  keys = {s for _, s in sents}
                  added = [{'section': sec, 'text': s} for sec, s in sents if s not in prev]
                  removed = sorted(prev - keys)
                  rows.append({'event_key': ev['event_key'], 'title': title, 'section_filter': anchor.get('section'),
                               'resolved_by_search': anchor.get('resolved_by_search', False),
                               'revid': r['revid'], 'timestamp': r['timestamp'], 'baseline': i == 0,
                               'wikitext_sha256': hashlib.sha256(raw.encode()).hexdigest(),
                               'edits_that_day': sum(1 for x in revs if x['timestamp'][:10] == r['timestamp'][:10]),
                               'added': added if i else [], 'removed': removed if i else [],
                               'sentence_count': len(keys)})
                  prev = keys
              print(ev['event_key'][:40], title, 'kept revisions', len(kept), flush=True)

          except Exception as exc:  # one bad anchor must not stop a multi-hour run
            rows.append({'event_key': ev['event_key'], 'anchor': anchor, 'error': f'{type(exc).__name__}: {exc}'[:300]})
            print(ev['event_key'][:40], 'anchor failed:', type(exc).__name__, exc, flush=True)
        path.write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows))


if __name__ == '__main__':
    main()
