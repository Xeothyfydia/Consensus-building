"""Find extra nonpolitical events for the multi-checkpoint VALIDATION split, from subjects that have no
family in any single-cutoff split.

Why: the single-cutoff validation set has 28 nonpolitical questions, but almost all are weekly gas, diesel,
TSA or reserve markets that open a few days before they resolve, so only one can carry three checkpoints.
This script screens settled Kalshi markets from chosen series (central banks and data releases whose
subject is new to the project) with the same checkpoint rules as screen_multi_checkpoint_candidates.py.

Rules (label-agnostic):
- decisive bound = the market's close time; if the daily price sits at <= 0.03 or >= 0.97 from some day up to
  close, the bound moves to that day (the outcome was effectively public earlier).
- one market per event: among eligible markets, the one whose crowd at the middle checkpoint is nearest 0.5.
- family = <series>-<event date>, split = validation, domain = nonpolitical.
Labels (market result) go to validation_extension_labels_DO_NOT_PROMPT.json only.

Output: training_data/multi_checkpoint_v1/validation_extension.json
"""
import datetime as dt
import json
import urllib.parse
from pathlib import Path

import screen_multi_checkpoint_candidates as sc

ROOT = Path(__file__).resolve().parent
DIR = ROOT / 'training_data/multi_checkpoint_v1'
# Kalshi central-bank and data-release series on new subjects (Norges Bank, SNB, Turkey, UK/euro/Japan/
# Australia/Germany CPI, durable goods, sentiment ...) were screened on Dec 3 2026: none qualified, because
# their markets open 2 to 6 weeks before resolution. Add a series here to screen it again.
SERIES = {}
# Long-running Polymarket events on subjects new to the project: slug -> (family, Wikipedia anchors)
POLYMARKET = {
    'nasa-artemis-ii': ('nasa-artemis-ii-launch-2026', [{'title': 'Artemis II'}]),
    'deepseek-v4-released-by-march-31': ('deepseek-v4-release-2026', [{'search': 'DeepSeek'}]),
    'who-will-acquire-warner-bros-discovery': ('warner-bros-discovery-acquisition-2026',
                                               [{'search': 'Warner Bros. Discovery'}]),
    'who-will-win-the-2026-fields-medal': ('fields-medal-2026', [{'title': 'Fields Medal'},
                                                                 {'search': 'International Congress of Mathematicians 2026'}]),
    'gta-6-launch-postponed-again': ('gta-6-release-date-2026', [{'title': 'Grand Theft Auto VI'}]),
    'which-cities-will-waymo-launch-in-by-june-30': ('waymo-city-launches-june-2026', [{'title': 'Waymo'}]),
    'will-tesla-launch-robotaxis-in-california-by-june-30': ('tesla-robotaxi-california-june-2026',
                                                          [{'search': 'Tesla Robotaxi'}]),
    'will-apple-release-airtag-2-by-june-30': ('apple-airtag-2-release-2026', [{'title': 'AirTag'}]),
    'kimi-k3-released-by': ('kimi-k3-release-2026', [{'search': 'Moonshot AI Kimi'}]),
    'grok-5-released-by': ('grok-5-release-2026', [{'search': 'Grok chatbot xAI'}]),
    'which-banks-will-fail-by-june-30': ('us-bank-failures-june-2026',
                                         [{'search': 'List of bank failures in the United States 2008 present'}]),
    'discord-ipo-closing-market-cap': ('discord-ipo-2026', [{'title': 'Discord'}]),
    'databricks-ipo-closing-market-cap': ('databricks-ipo-2026', [{'title': 'Databricks'}]),
    'glencore-and-rio-tinto-merger-announced-by-june-30': ('glencore-rio-tinto-merger-2026',
                                                           [{'title': 'Glencore'}, {'title': 'Rio Tinto'}]),
    'tesla-and-xai-merger-officially-announced-by-june-30': ('tesla-xai-merger-2026', [{'title': 'XAI (company)'}]),
    'anthropic-claude-score-on-humanitys-last-exam-by-june-30': ('humanitys-last-exam-claude-june-2026',
                                                           [{'search': "Humanity's Last Exam benchmark"}]),
    'openai-implements-ads-on-llm-by-december-31': ('chatgpt-ads-2026', [{'title': 'ChatGPT'}]),
    'bank-of-russia-decision-in-april': ('bank-of-russia-april-2026-decision', [{'title': 'Central Bank of Russia'}]),
    'swiss-national-bank-decision-in-march': ('swiss-national-bank-march-2026-decision',
                                              [{'title': 'Swiss National Bank'}]),
    'veo-4-released-by': ('google-veo-4-release-2026', [{'search': 'Veo text-to-video model Google'}]),
    'will-apple-release-a-new-version-of-the-apple-tv-by-march-31': ('apple-tv-hardware-march-2026',
                                                                       [{'search': 'Apple TV digital media player'}]),
    'meta-mango-model-released-by': ('meta-mango-model-release-2026', [{'search': 'Meta AI Superintelligence Labs'}]),
    'new-half-life-game-by': ('new-half-life-game-2026', [{'title': 'Half-Life (series)'}]),
    'will-ubisoft-announce-bankruptcy-by-june-30': ('ubisoft-bankruptcy-june-2026', [{'title': 'Ubisoft'}]),
    'will-sam-altman-get-openai-equity-by-june-30': ('sam-altman-openai-equity-2026', [{'title': 'Sam Altman'}]),
    'will-apple-release-a-macbook-with-cellular-connectivity-by-june-30': ('apple-cellular-macbook-2026',
                                                                            [{'title': 'MacBook Pro'}]),
    'openai-1t-valuation-in-2025': ('openai-1t-valuation', [{'title': 'OpenAI'}]),
    'aws-service-disrupted-by-march-31': ('aws-outage-march-2026', [{'title': 'Amazon Web Services'}]),
}
KALSHI = sc.KALSHI
START, END = dt.datetime(2026, 2, 1, tzinfo=dt.timezone.utc), dt.datetime(2026, 11, 30, tzinfo=dt.timezone.utc)


def series_markets(series):
    out = []
    events, _ = sc.fetch_json(f'{KALSHI}/events?' + urllib.parse.urlencode(
        {'series_ticker': series, 'status': 'settled', 'with_nested_markets': 'true', 'limit': 200}), 'kevents')
    for e in (events or {}).get('events', []):
        markets = e.get('markets') or []
        if not markets:
            h, _ = sc.fetch_json(f"{KALSHI}/historical/markets?" + urllib.parse.urlencode(
                {'event_ticker': e['event_ticker'], 'limit': 100}), 'khmarkets')
            markets = (h or {}).get('markets', [])
        for m in markets:
            out.append((e, m))
    return out


def early_bound(points, close):
    """First day from which every daily price up to close is <= 0.03 or >= 0.97."""
    bound = close
    for p in reversed(points):
        if p['p'] <= 0.03 or p['p'] >= 0.97:
            bound = min(bound, dt.datetime.fromtimestamp(p['t'], dt.timezone.utc))
        else:
            break
    return bound


def polymarket_events(chosen, labels):
    import subprocess
    for slug, (family, anchors) in POLYMARKET.items():
        out = subprocess.run(['curl', '-s', '--compressed', '-m', '60',
                              'https://gamma-api.polymarket.com/events?' + urllib.parse.urlencode({'slug': slug})],
                             capture_output=True).stdout
        try:
            ev = [e for e in json.loads(out) if e['slug'].startswith(slug)][0]
        except Exception:
            print('polymarket event not found', slug)
            continue
        best = None
        for m in ev.get('markets', []):
            end = min(sc.utc(m[k]) for k in ('endDate', 'closedTime') if m.get(k))
            opened, points, err = sc.polymarket_series(m['conditionId'], end - dt.timedelta(days=sc.MAX_LOOKBACK_DAYS), end)
            if err or not points:
                continue
            bound = early_bound(points, end)
            window_end = bound - dt.timedelta(days=1)
            window_start = max(opened, bound - dt.timedelta(days=sc.MAX_LOOKBACK_DAYS))
            if (window_end - window_start).days < 42:
                continue
            cps = sc.place_checkpoints(window_start, window_end, [p for p in points if p['t'] < bound.timestamp()])
            if len(cps) < sc.MIN_CHECKPOINTS:
                continue
            mid = abs(cps[len(cps) // 2]['crowd'] - 0.5)
            if best and best[0] <= mid:
                continue
            outcome = json.loads(m.get('outcomePrices') or '[]')
            best = (mid, {
                'event_key': f"polymarket:{m['conditionId']}", 'split': 'validation', 'domain': 'nonpolitical',
                'family': family, 'subject': ev['title'], 'question': m['question'],
                'rules_primary': m.get('description', ''), 'market_open_utc': opened.isoformat(),
                'close_utc': end.isoformat(), 'decisive_bound_utc': bound.isoformat(),
                'window_start_utc': window_start.isoformat(), 'anchors': anchors,
                'checkpoints': [{'as_of_utc': c['as_of'].isoformat(), 'crowd_probability': c['crowd'],
                                 'crowd_observed_at_utc': c['crowd_observed_at'].isoformat()} for c in cps]},
                    {'outcome_prices': outcome, 'outcomes': json.loads(m.get('outcomes') or '[]')})
        if best:
            chosen.append(best[1])
            labels[best[1]['event_key']] = best[2]
        print(slug, 'eligible' if best else 'not eligible', flush=True)


def main():
    taken = set()
    for split in ('train', 'validation', 'test'):
        for l in open(ROOT / f'training_data/simple_forecasting_v1/verification/{split}.jsonl'):
            taken.add(json.loads(l)['event_key'])
    chosen, labels, screened = [], {}, 0
    for series, subject in SERIES.items():
        by_event = {}
        for e, m in series_markets(series):
            close = sc.utc(m['close_time'])
            if not START <= close <= END or f"kalshi:{m['ticker']}" in taken:
                continue
            screened += 1
            opened, points, err = sc.kalshi_series(m['ticker'], close - dt.timedelta(days=sc.MAX_LOOKBACK_DAYS), close)
            if err or not points:
                continue
            bound = early_bound(points, close)
            window_end = bound - dt.timedelta(days=1)
            window_start = max(opened, bound - dt.timedelta(days=sc.MAX_LOOKBACK_DAYS))
            if (window_end - window_start).days < 42:
                continue
            cps = sc.place_checkpoints(window_start, window_end, [p for p in points if p['t'] < bound.timestamp()])
            if len(cps) < sc.MIN_CHECKPOINTS:
                continue
            mid = cps[len(cps) // 2]['crowd']
            rec = {'event_key': f"kalshi:{m['ticker']}", 'split': 'validation', 'domain': 'nonpolitical',
                   'family': f"{series.lower()}-{e['event_ticker'].split('-', 1)[1].lower()}", 'subject': subject,
                   'question': m.get('title') + (f" [Yes: {m['yes_sub_title']}]" if m.get('yes_sub_title') else ''),
                   'rules_primary': m.get('rules_primary', ''), 'market_open_utc': opened.isoformat(),
                   'close_utc': close.isoformat(), 'decisive_bound_utc': bound.isoformat(),
                   'window_start_utc': window_start.isoformat(),
                   'checkpoints': [{'as_of_utc': c['as_of'].isoformat(), 'crowd_probability': c['crowd'],
                                    'crowd_observed_at_utc': c['crowd_observed_at'].isoformat()} for c in cps],
                   '_mid': abs(mid - 0.5)}
            if rec['family'] not in by_event or rec['_mid'] < by_event[rec['family']]['_mid']:
                by_event[rec['family']] = rec
                labels[rec['event_key']] = m.get('result')
        for rec in by_event.values():
            rec.pop('_mid')
            chosen.append(rec)
        print(series, 'eligible events:', len(by_event), flush=True)
    polymarket_events(chosen, labels)
    keep = {r['event_key'] for r in chosen}
    out = {'description': __doc__.split('\n\n')[0] + ' See find_validation_extension.py for the rules.',
           'screened_markets': screened, 'events': chosen}
    (DIR / 'validation_extension.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    (DIR / 'validation_extension_labels_DO_NOT_PROMPT.json').write_text(json.dumps(
        {k: v for k, v in labels.items() if k in keep}, indent=1) + '\n')
    print(len(chosen), 'events,', len({r['family'] for r in chosen}), 'families')


if __name__ == '__main__':
    main()
