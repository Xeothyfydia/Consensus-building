"""Build multi-checkpoint pilot records from Wikipedia revision diffs.

Inputs
  training_data/multi_checkpoint_v1/pilot_events.json      events, checkpoints, crowd values
  work/multi_checkpoint/wiki_diffs/*.jsonl                 from fetch_wiki_revision_diffs.py

Outputs (training_data/multi_checkpoint_v1/pilot/)
  timelines.jsonl         one row per accepted timeline entry
  checkpoints.jsonl       one row per checkpoint: prompt input, no label
  leak_audit_DO_NOT_PROMPT.json   rejected entries/checkpoints and why

Timeline entries are sentences that Wikipedia editors added between two daily
revisions, kept verbatim (no model rewriting, so the writer cannot know the outcome).
An entry is visible at a checkpoint only if its revision is at least 24 hours older.
Labels are not read here; join them at training time from the verified set.
"""
import argparse
import datetime as dt
import difflib
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIR = ROOT / 'training_data/multi_checkpoint_v1'
DIFFS = ROOT / 'work/multi_checkpoint/wiki_diffs'
DIFFS_R2 = ROOT / 'work/multi_checkpoint/wiki_diffs_r2'  # round 2 (re-anchored thin events) wins when present
TOKEN_CAP = 2048
VISIBILITY_LAG = dt.timedelta(hours=24)
MAX_ENTRY_WORDS = 60
REWORD_RATIO = 0.9
NEAR_DUP_RATIO = 0.8

HINDSIGHT = re.compile(r'\b(would later|would go on|went on to|ultimately|eventually|in hindsight|'
                       r'final result|proved to be|turned out|was later)\b', re.I)
SALIENT = re.compile(r'\b(poll|polling|survey|ruling|ruled|court|vote[ds]?|voted|announce[ds]?|withdr[ae]w|'
                     r'resign|fired|dismiss|indict|charged|endorse|nominat|primary|debate|sanction|tariff|'
                     r'agreement|talks|summit|ceasefire|signed|veto|passed|rejected|approved|elected|'
                     r'appointed|arrest|extradit|rate|inflation|hike|cut|percent|%)\w*', re.I)
SKIP_SECTIONS = re.compile(r'^(external links|references|see also|notes|further reading|endorsements?|'
                           r'potential|publicly expressed interest|filed paperwork|'
                           r'personal life|early life|education)\b', re.I)
MIN_ENTRY_WORDS = 8
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
DATE_DMY = re.compile(rf'\b(\d{{1,2}}) ({MONTHS}) (20\d\d)\b')
DATE_MDY = re.compile(rf'\b({MONTHS}) (\d{{1,2}}),? (20\d\d)\b')
MONTH_YEAR = re.compile(rf'\b({MONTHS}) (20\d\d)\b')


def utc(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(dt.timezone.utc)


def count_tokens(text, tok=None):
    if tok is not None:
        return len(tok.encode(text))
    return int(len(text) / 3.6) + 1  # conservative estimate for Qwen2.5 on English prose


def latest_date_mentioned(text):
    """Latest explicit calendar date in the text, or None. Month-year counts as that month's first day."""
    dates = []
    for d, m, y in DATE_DMY.findall(text):
        dates.append(dt.datetime.strptime(f'{d} {m} {y}', '%d %B %Y'))
    for m, d, y in DATE_MDY.findall(text):
        dates.append(dt.datetime.strptime(f'{d} {m} {y}', '%d %B %Y'))
    for m, y in MONTH_YEAR.findall(text):
        dates.append(dt.datetime.strptime(f'1 {m} {y}', '%d %B %Y'))
    return max(dates).replace(tzinfo=dt.timezone.utc) if dates else None


def mentions_future_as_past(text, public_at):
    """True if the sentence states a past-tense fact dated after it was written."""
    latest = latest_date_mentioned(text)
    if latest is None or latest <= public_at:
        return False
    # Scheduled future events ("will be held on 3 November 2026") are legitimate.
    return not re.search(r'\b(will|scheduled|is to|are to|expected|planned|due to|set to|upcoming)\b', text, re.I)


EXCLUDE_TITLES = {}
_r2 = DIR / 'pilot_round2_anchors.json'
if _r2.exists():
    EXCLUDE_TITLES = json.load(open(_r2)).get('exclude_titles', {})
DIFF_DIRS = [DIFFS_R2, DIFFS]  # first existing file wins; --set full uses wiki_diffs_v2 only


def similar(a, b, threshold):
    """difflib ratio >= threshold, with cheap upper bounds checked first (same result, much faster)."""
    la, lb = len(a), len(b)
    if not la + lb or 2 * min(la, lb) / (la + lb) < threshold:
        return la + lb == 0
    m = difflib.SequenceMatcher(None, a, b)
    return m.real_quick_ratio() >= threshold and m.quick_ratio() >= threshold and m.ratio() >= threshold


TABLE_CELL = re.compile(r', (?=[^,:;]{1,60}: )')
REFRESH_ONLY = re.compile(r'^(as of|last updated|updated|date updated)\s*:', re.I)


def table_key(raw):
    """Cells of a table row minus 'As of'-style columns, or None if raw is not a table row."""
    if not raw.startswith('Table row: '):
        return None
    # values only, so renaming a column header ('Date(s) administered' -> 'Dates administered') is not news
    return tuple(tidy(c.split(': ', 1)[-1]) for c in TABLE_CELL.split(raw[len('Table row: '):])
                 if not REFRESH_ONLY.match(c))


def tidy(text):
    """Remove wikitable leftovers: image sizes ('110px'), stray cell pipes, 'nowrap'."""
    text = re.sub(r'\b\d{2,3}px', '', text)
    text = re.sub(r'(^|\s)\*(?=\S)', r'\1', text)
    text = re.sub(r'(^|[\s:;,])(?:nowrap\s*)?\|\s*', r'\1', text)
    return ' '.join(text.split())


def same_fact(a, b, threshold):
    """Table rows are the same fact only if every cell except the 'As of' date is identical, so a rating
    moving from Lean R to Tossup, or a new poll, is kept. Prose uses the difflib ratio."""
    ka, kb = table_key(a), table_key(b)
    if ka is not None or kb is not None:
        return ka == kb
    return similar(a, b, threshold)


def load_entries(event_key, audit, official=None):
    slug = re.sub(r'[^A-Za-z0-9]+', '_', event_key)[:80]
    path = next((d / f'{slug}.jsonl' for d in DIFF_DIRS if (d / f'{slug}.jsonl').exists()), None)
    if path is None and not official:
        return None
    rows = [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()] if path else []
    by_title = {}
    for r in rows:
        if r.get('title') in EXCLUDE_TITLES.get(event_key, []):
            continue
        if r.get('error'):
            audit.append({'event_key': event_key, 'issue': r['error'], 'detail': r.get('anchor') or r.get('title')})
            continue
        by_title.setdefault(r['title'], []).append(r)
    entries, raw_of = [], {}
    for title, revs in by_title.items():
        revs.sort(key=lambda r: r['timestamp'])
        for i, r in enumerate(revs):
            if r['baseline']:
                continue
            later_removed = set(revs[i + 1]['removed']) if i + 1 < len(revs) else None
            for a in r['added']:
                raw = a['text']  # exactly as stored, for comparisons with removed sentences
                s = tidy(raw)
                why = None
                parts = [x.strip() for x in (a['section'] or '').split('>') if x.strip()]
                if s.startswith('Table row: ') or len(s.split()) < 12:
                    # list items and table rows only make sense with their heading, e.g. "Withdrawn: Jane Doe"
                    s = (' > '.join(parts[-2:]) + ': ' if parts else '') + s.replace('Table row: ', '')
                if any(SKIP_SECTIONS.match(x) for x in parts):
                    why = 'list_or_boilerplate_section'
                elif len(s.split()) < MIN_ENTRY_WORDS:
                    why = 'too_short'
                elif any(same_fact(raw, old, REWORD_RATIO) for old in r['removed']):
                    why = 'cosmetic_reword'
                elif later_removed is None:
                    why = 'persistence_unverified'
                elif raw in later_removed:
                    why = 'reverted_next_day'
                elif HINDSIGHT.search(s):
                    why = 'hindsight_wording'
                elif mentions_future_as_past(s, utc(r['timestamp'])):
                    why = 'date_after_public_at'
                if why:
                    audit.append({'event_key': event_key, 'issue': why, 'revid': r['revid'], 'text': s[:200]})
                    continue
                words = s.split()
                text = ' '.join(words[:MAX_ENTRY_WORDS]) + (' ...' if len(words) > MAX_ENTRY_WORDS else '')
                raw_of[f"{event_key}#{r['revid']}#{len(entries)}"] = raw
                entries.append({'entry_id': f"{event_key}#{r['revid']}#{len(entries)}", 'event_key': event_key,
                                'public_at_utc': r['timestamp'], 'text': text, 'section': a['section'],
                                'salient': bool(SALIENT.search(s)),
                                'source': {'wiki_title': title, 'oldid': r['revid'],
                                           'wikitext_sha256': r['wikitext_sha256']}})
    for e in official or []:  # dated official-release sentences (fetch_official_releases.py)
        raw = e['text']
        if HINDSIGHT.search(raw):
            why = 'hindsight_wording'
        elif mentions_future_as_past(raw, utc(e['public_at_utc'])):
            why = 'date_after_public_at'
        else:
            why = None
        if why:
            audit.append({'event_key': event_key, 'issue': why, 'url': e['source']['url'], 'text': raw[:200]})
            continue
        words = raw.split()
        e = dict(e, entry_id=f"{event_key}#official#{len(entries)}", event_key=event_key,
                 text=' '.join(words[:MAX_ENTRY_WORDS]) + (' ...' if len(words) > MAX_ENTRY_WORDS else ''))
        raw_of[e['entry_id']] = raw
        entries.append(e)
    # identical sentences added to two anchors: keep the earliest
    # and drop near-duplicates of an earlier entry (a later edit re-wording the same fact)
    unique = []
    for e in sorted(entries, key=lambda e: e['public_at_utc']):
        if any(same_fact(raw_of[e['entry_id']], raw_of[u['entry_id']], NEAR_DUP_RATIO) for u in unique):
            audit.append({'event_key': event_key, 'issue': 'near_duplicate', 'text': e['text'][:200]})
            continue
        unique.append(e)
    return unique


OFFICIAL_DIR = DIR / 'official'
OFFICIAL_LEAD_DAYS = 45  # releases this long before the window still describe the starting situation


def official_entries(ev, mapping):
    """Sentences from official releases mapped to the event's family (official_sources.json)."""
    spec = mapping.get(ev['event_key']) or mapping.get(ev['family'])
    if not spec:
        return []
    start = utc(ev['window_start_utc']) - dt.timedelta(days=OFFICIAL_LEAD_DAYS)
    bound = utc(ev['decisive_bound_utc'])
    out = []
    for src in spec['sources']:
        path = OFFICIAL_DIR / f'{src}.jsonl'
        if not path.exists():
            continue
        for r in map(json.loads, path.read_text(encoding='utf-8').splitlines()):
            t = utc(r['published_at_utc'])
            if not start <= t < bound or (spec.get('kinds') and r['kind'] not in spec['kinds']):
                continue
            match = spec.get('match')
            match = match.get(src) if isinstance(match, dict) else match  # {source: regex} or one regex for all
            if match and not re.search(match, r.get('title', '')):  # title includes the speaker's byline
                continue
            source = {'url': r['url']}
            if 'sha256' in r:
                source['sha256'] = r['sha256']
            else:
                digest = hashlib.sha256('\n'.join(r['sentences']).encode('utf-8')).hexdigest()
                if digest != r['sentences_sha256']:
                    raise ValueError(f"Source transcription checksum mismatch: {r['url']}")
                source['sentences_sha256'] = digest
            source['kind'] = r['kind']
            for sentence in r['sentences']:
                out.append({'public_at_utc': r['published_at_utc'].replace('+00:00', 'Z'), 'text': sentence,
                            'section': f"official:{src}:{r['kind']}", 'salient': r['kind'] in spec.get('salient_kinds', [r['kind']]),
                            'source': source})
    return out


def load_checkpoint_evidence(path):
    evidence = {}
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():
            record = json.loads(line)
            key = record['checkpoint_id']
            if key in evidence:
                raise ValueError(f'Duplicate evidence record: {key}')
            evidence[key] = record['evidence']
    return evidence


def validate_evidence(checkpoint_id, item, crowd_observed, as_of):
    published = utc(item['published_at_utc'])
    observed_dates = re.findall(r'\b\d{4}-\d{2}-\d{2}\b', item.get('observed', ''))
    if (any(dt.date.fromisoformat(day) > published.date() for day in observed_dates)
            or published >= crowd_observed or published + VISIBILITY_LAG > as_of
            or item['kind'] not in ('hard_number', 'state_fact')
            or not item['source_url'].startswith(('https://', 'http://')) or not item['text'].strip()):
        raise ValueError(f'Invalid or late evidence for {checkpoint_id}: {item}')


def render(ev, cp, background, lines):
    parts = [f"Question: {ev['question']}"]
    if ev.get('resolution_criteria'):
        parts.append(f"Resolution criteria: {ev['resolution_criteria']}")
    if background:
        parts.append(f"Background: {background}")
    parts.append('Timeline (oldest first):\n' + ('\n'.join(lines) if lines else '- No recorded changes yet.'))
    for item in cp.get('evidence', []):
        kind = {'hard_number': 'Hard number', 'state_fact': 'State fact'}[item['kind']]
        parts.append(f"{kind} (published {item['published_at_utc'][:10]}): {item['text']}")
    as_of = cp['as_of_utc'][:10]
    parts.append(f"As of {as_of}, the crowd probability is {cp['crowd_probability']:.3f}.")
    return '\n\n'.join(parts)


def select_lines(ev, cp, background, visible, tok):
    """Keep salient entries first, newest first, then others newest first, until the cap."""
    base = count_tokens(render(ev, cp, background, []), tok)
    budget = TOKEN_CAP - base
    salient = sorted([e for e in visible if e['salient']], key=lambda e: e['public_at_utc'], reverse=True)
    other = sorted([e for e in visible if not e['salient']], key=lambda e: e['public_at_utc'], reverse=True)
    kept, used = [], 0
    for e in salient + other:
        line = f"- {e['public_at_utc'][:10]}: {e['text']}"
        cost = count_tokens(line, tok) + 1
        if used + cost > budget:
            continue
        kept.append(e)
        used += cost
    kept.sort(key=lambda e: e['public_at_utc'])
    dropped = [e['entry_id'] for e in visible if e not in kept]
    return kept, dropped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tokenizer', default='', help='path to a local Qwen2.5 tokenizer.json for exact counts')
    ap.add_argument('--set', default='pilot', choices=['pilot', 'full'],
                    help='pilot: 30 pilot events; full: every event in full_anchors.json (diffs from wiki_diffs_v2)')
    args = ap.parse_args()
    global DIFF_DIRS
    tok = None
    if args.tokenizer:
        from tokenizers import Tokenizer
        hf = Tokenizer.from_file(args.tokenizer)
        tok = type('QwenCount', (), {'encode': staticmethod(lambda s: hf.encode(s).ids)})
    criteria = {}
    for split in ('train', 'validation', 'test'):
        for l in open(ROOT / f'training_data/simple_forecasting_v1/verification/{split}.jsonl'):
            r = json.loads(l)
            criteria[r['event_key']] = r['input']['resolution_criteria']
    if args.set == 'pilot':
        pilot = json.load(open(DIR / 'pilot_events.json'))
        for ev in pilot['events']:
            ev['split'] = pilot['split']
        out = DIR / 'pilot'
        mapping = {}
    else:
        DIFF_DIRS = [ROOT / 'work/multi_checkpoint/wiki_diffs_v2']
        domains = json.load(open(DIR / 'family_domains.json'))['families']
        spec = json.load(open(DIR / 'full_anchors.json'))
        EXCLUDE_TITLES.update(spec.get('exclude_titles', {}))
        screens = {}
        for split in ('train', 'validation', 'test'):
            for e in json.load(open(DIR / f'candidate_screen_{split}.json'))['events']:
                screens[e['event_key']] = e
        mapping = json.load(open(DIR / 'official_sources.json'))['map']
        events = list(spec['events'])
        for na in spec['no_anchor_events']:  # central-bank and data-release events: official releases only
            e = screens[na['event_key']]
            if mapping.get(e['event_key']) or mapping.get(e['family']):
                events.append({k: e[k] for k in ('event_key', 'split', 'family', 'question', 'window_start_utc',
                                                   'decisive_bound_utc')})
        pilot = {'events': [dict(e, domain=domains.get(e['family'], 'unknown'),
                                 checkpoints=screens[e['event_key']]['checkpoints']) for e in events]}
        # extra validation events on new nonpolitical subjects (find_validation_extension.py); they carry
        # their own checkpoints and resolution text
        # and train expansion events chosen for busy Wikipedia pages (find_expansion_events.py)
        for ext in (DIR / 'validation_extension.json', DIR / 'expansion_events.json'):
            if not ext.exists():
                continue
            for e in json.load(open(ext))['events']:
                criteria[e['event_key']] = e.get('rules_primary', '')
                pilot['events'].append(e)
        out = DIR / 'full'
    out.mkdir(exist_ok=True)
    audit, timelines, checkpoints, missing = [], [], [], []
    evidence = load_checkpoint_evidence(DIR / 'expansion_evidence.jsonl') if args.set == 'full' else {}
    for ev in pilot['events']:
        ev = dict(ev, resolution_criteria=criteria.get(ev['event_key'], ''))
        entries = load_entries(ev['event_key'], audit, official_entries(ev, mapping))
        if entries is None:
            missing.append(ev['event_key'])
            continue
        timelines.extend(entries)
        bound = utc(ev['decisive_bound_utc'])
        for pos, cp in enumerate(ev['checkpoints'], 1):
            as_of = utc(cp['as_of_utc'])
            if as_of >= bound or utc(cp['crowd_observed_at_utc']) > as_of:
                audit.append({'event_key': ev['event_key'], 'issue': 'checkpoint_time', 'as_of_utc': cp['as_of_utc']})
                continue
            checkpoint_id = f"{ev['event_key']}@{as_of:%Y%m%d}"
            items = evidence.pop(checkpoint_id, None)
            if items is not None:
                for item in items:
                    validate_evidence(checkpoint_id, item, utc(cp['crowd_observed_at_utc']), as_of)
                cp = dict(cp, evidence=items)
            visible = [e for e in entries if utc(e['public_at_utc']) + VISIBILITY_LAG <= as_of]
            background = ''  # pinned pre-window background is added in a later pass
            kept, dropped = select_lines(ev, cp, background, visible, tok)
            lines = [f"- {e['public_at_utc'][:10]}: {e['text']}" for e in kept]
            prompt = render(ev, cp, background, lines)
            if items and count_tokens(prompt, tok) > TOKEN_CAP:
                raise ValueError(f'Evidence exceeds prompt token cap for {checkpoint_id}')
            checkpoints.append({
                'checkpoint_id': checkpoint_id,
                **({'evidence': items} if items is not None else {}),
                'event_key': ev['event_key'], 'family': ev['family'], 'domain': ev['domain'], 'split': ev['split'],
                'position': pos, 'of': len(ev['checkpoints']), 'as_of_utc': cp['as_of_utc'],
                'crowd_probability': cp['crowd_probability'], 'crowd_observed_at_utc': cp['crowd_observed_at_utc'],
                'visible_entry_ids': [e['entry_id'] for e in kept], 'trimmed_entry_ids': dropped,
                'prompt_tokens': count_tokens(prompt, tok), 'token_count_method': 'tokenizer' if tok else 'chars/3.6',
                'input': prompt})
    if evidence:
        raise ValueError(f'Evidence for unknown checkpoints: {sorted(evidence)[:3]}')
    (out / 'timelines.jsonl').write_text(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in timelines))
    (out / 'checkpoints.jsonl').write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in checkpoints))
    issues = {}
    for a in audit:
        issues[a['issue']] = issues.get(a['issue'], 0) + 1
    (out / 'leak_audit_DO_NOT_PROMPT.json').write_text(json.dumps(
        {'issue_counts': issues, 'events_without_diffs': missing, 'rejections': audit}, indent=1, ensure_ascii=False) + '\n')
    coverage = {}
    for c in checkpoints:
        k = f"{c['split']}/{c['domain']}"
        row = coverage.setdefault(k, {'events': set(), 'checkpoints': 0, 'checkpoints_with_5plus_entries': 0})
        row['events'].add(c['event_key'])
        row['checkpoints'] += 1
        row['checkpoints_with_5plus_entries'] += len(c['visible_entry_ids']) >= 5
    coverage = {k: dict(v, events=len(v['events'])) for k, v in sorted(coverage.items())}
    (out / 'coverage.json').write_text(json.dumps(coverage, indent=1) + '\n')
    print(json.dumps(coverage))
    toks = sorted(c['prompt_tokens'] for c in checkpoints) or [0]
    per_cp = sorted(len(c['visible_entry_ids']) for c in checkpoints) or [0]
    print(json.dumps({'events_built': len(pilot['events']) - len(missing), 'events_without_diffs': len(missing),
                      'timeline_entries': len(timelines), 'checkpoints': len(checkpoints),
                      'prompt_tokens_median': toks[len(toks) // 2], 'prompt_tokens_max': toks[-1],
                      'entries_per_checkpoint_median': per_cp[len(per_cp) // 2],
                      'checkpoints_trimmed': sum(1 for c in checkpoints if c['trimmed_entry_ids']),
                      'rejections': issues}, indent=1))


if __name__ == '__main__':
    main()
