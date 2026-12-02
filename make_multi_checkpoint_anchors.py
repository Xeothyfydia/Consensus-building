"""Choose Wikipedia anchor articles for every eligible multi-checkpoint event.

Anchors, in order:
  1. English Wikipedia revisions already used as verified background for the event (title read from
     the stored payload, else resolved from the revision id at fetch time).
  2. Rules for US races: House district -> "<year> United States House of Representatives elections in
     <State>" restricted to "District N"; Senate -> "<year> United States Senate election in <State>";
     governor -> "<year> <State> gubernatorial election".
  3. A few hand-picked pages for events with neither (Brazil, Taiwan, Cape Verde...), flagged search.
  4. Pilot round-2 anchors for the pilot events, minus excluded titles.
Events with no anchor (mostly central-bank and data-release questions) are listed separately; they need
official-release timelines instead.

Output: training_data/multi_checkpoint_v1/full_anchors.json (no labels).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIR = ROOT / 'training_data/multi_checkpoint_v1'
VER = ROOT / 'training_data/simple_forecasting_v1/verification'

STATES = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California', 'CO': 'Colorado',
    'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
    'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana',
    'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota',
    'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
    'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina',
    'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania',
    'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas',
    'UT': 'Utah', 'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
    'WI': 'Wisconsin', 'WY': 'Wyoming'}
AT_LARGE = {'AK', 'DE', 'ND', 'SD', 'VT', 'WY'}
STATE_NAMES = sorted(STATES.values(), key=len, reverse=True)
MANUAL = {
    'Brazilian presidential': [{'title': '2026 Brazilian general election'}],
    "Brazil's presidential runoff": [{'title': '2026 Brazilian general election'}],
    'Taichung mayoral': [{'search': '2026 Taichung mayoral election'}],
    'Cape Verde presidential': [{'search': '2026 Cape Verdean presidential election'}],
    'War Materiel Act': [{'search': 'Swiss War Materiel Act amendment referendum'}],
    'capture Sofiivka': [{'search': 'Sofiivka Donetsk Oblast Russian offensive 2026'}],
    # nonpolitical events without a background revision (Dec 2 2026)
    'launch Neutron': [{'search': 'Neutron rocket Rocket Lab'}],
    'Tesla Inc. report': [{'search': 'Tesla, Inc.'}],
    'best AI model': [{'search': 'LMArena'}, {'search': 'Claude language model Anthropic'}],
    'largest company in the world by market cap': [{'search': 'List of public corporations by market capitalization'}],
    'Lemonade Inc.': [{'search': 'Lemonade, Inc. insurance company'}],
    'strategic oil inventories': [{'search': 'China strategic petroleum reserve'}],
}


def payload_title(source):
    path = ROOT / source.get('payload_file', '')
    if not path.is_file():
        return None
    try:
        pages = json.loads(path.read_bytes())['query']['pages']
        page = pages[0] if isinstance(pages, list) else next(iter(pages.values()))
        return page['title']
    except Exception:
        return None


def rule_anchors(q):
    year = (re.search(r'\b(20\d\d)\b', q) or [None, '2026'])[1]
    out = []
    m = re.search(r'\b([A-Z]{2})-?(\d{1,2}|AL)\b', q)
    if m and m.group(1) in STATES and re.search(r'House|[Nn]ominee', q):
        st, n = m.group(1), m.group(2)
        section = 'At-large' if st in AT_LARGE or n == 'AL' else f'District {int(n)}'
        out.append({'title': f'{year} United States House of Representatives elections in {STATES[st]}',
                    'section': section})
    state = next((s for s in STATE_NAMES if s in q), None)
    if state and re.search(r'Senate (race|seat|election)|Senate race|for Senate|Senate in', q) and 'House seats' not in q:
        out.append({'title': f'{year} United States Senate election in {state}'})
    if state and re.search(r'[Gg]overnor|gubernatorial', q):
        out.append({'title': f'{year} {state} gubernatorial election'})
    if state and re.search(r'House seats in', q):
        out.append({'title': f'{year} United States House of Representatives elections in {state}'})
    return out


def main():
    reviews = {r['event_key']: r for r in json.load(open(VER / 'event_reviews_DO_NOT_PROMPT.json'))}
    pilot = {e['event_key']: e for e in json.load(open(DIR / 'pilot_events.json'))['events']}
    r2spec = json.load(open(DIR / 'pilot_round2_anchors.json'))
    r2 = {e['event_key']: e for e in r2spec['events']}
    excluded = r2spec.get('exclude_titles', {})
    events, no_anchor = [], []
    for split in ('train', 'validation', 'test'):
        for e in json.load(open(DIR / f'candidate_screen_{split}.json'))['events']:
            if not e.get('eligible'):
                continue
            key, q = e['event_key'], e['question']
            anchors = []
            for s in reviews[key]['background_sources']:
                m = re.search(r'https://en\.wikipedia\.org/w/api\.php.*revids=(\d+)', s.get('source_url', ''))
                if m:
                    a = {'from_revid': int(m.group(1))}
                    title = payload_title(s)
                    if title:
                        a['title'] = title
                    anchors.append(a)
            anchors += rule_anchors(q)
            for k, v in MANUAL.items():
                if k in q:
                    anchors += v
            if key in r2:
                anchors += r2[key]['anchors']
            elif key in pilot:
                anchors += pilot[key]['anchors']
            seen, unique = set(), []
            for a in anchors:
                ident = (a.get('title') or a.get('search') or a.get('from_revid'), a.get('section'))
                if ident in seen or a.get('title') in excluded.get(key, []):
                    continue
                seen.add(ident)
                unique.append(a)
            rec = {'event_key': key, 'split': split, 'family': e['family'], 'question': q,
                   'window_start_utc': e['window_start_utc'], 'decisive_bound_utc': e['decisive_bound_utc'],
                   'anchors': unique}
            (events if unique else no_anchor).append(rec)
    out = {'description': 'Wikipedia anchors for every eligible multi-checkpoint event across splits. '
                          'See make_multi_checkpoint_anchors.py for the rules. search anchors take the top '
                          'search hit and are flagged resolved_by_search in the diffs for review.',
           'exclude_titles': excluded,
           'counts': {'events_with_anchors': len(events), 'events_without_anchors': len(no_anchor)},
           'events': events,
           'no_anchor_events': [{'event_key': r['event_key'], 'split': r['split'], 'question': r['question']}
                                for r in no_anchor]}
    (DIR / 'full_anchors.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    print(out['counts'])


if __name__ == '__main__':
    main()
