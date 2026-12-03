"""Find more multi-checkpoint events, chosen for a high chance of carrying enough checkpoints.

What predicts enough checkpoints (Dec 3 2026, 395 built events with Wikipedia diffs): the number of days on
which the anchor page gained text before the middle checkpoint. With 5 or more such days, 93% of events
had at least 3 checkpoints with 5+ entries; with 8 or more, 98%. Events whose page is created or first
edited only near resolution (unreleased AI models, surprise mergers) rarely qualify.

So this script takes long-running Polymarket events (open at least 60 days, no sports, weather, crypto
price or tweet-count markets) whose subject has a busy Wikipedia page: national and state elections,
award seasons, contests, wars, central-bank decisions (BIS speeches), company events with active pages.
fetch_wiki_revision_diffs.py --min-edit-days 5 then screens each event's page history before
downloading anything, so events that fail cost only a few API calls.

Rules (label-agnostic, same as find_validation_extension.py):
- decisive bound = min(endDate, closedTime), moved back to the first day from which every daily price
  stays <= 0.03 or >= 0.97;
- window = [max(market open, bound - 180 days), bound - 1 day], at least 42 days, 3+ checkpoints;
- one market per Polymarket event: the one whose crowd at the middle checkpoint is nearest 0.5;
- family: an existing family when the subject already has one (the event joins that family's split),
  else a new family. New families go to train. Events whose family is in validation or test are skipped,
  so the evaluation sets stay as they are.
- at most MAX_PER_FAMILY events per family.
Labels go to expansion_labels_DO_NOT_PROMPT.json only.

Output: training_data/multi_checkpoint_v1/expansion_events.json
"""
import datetime as dt
import json
import subprocess
import urllib.parse
from pathlib import Path

import screen_multi_checkpoint_candidates as sc
from find_validation_extension import early_bound

ROOT = Path(__file__).resolve().parent
DIR = ROOT / 'training_data/multi_checkpoint_v1'
MAX_PER_FAMILY = 3

T = lambda *titles: [{'title': t} for t in titles]  # noqa: E731
S = lambda *qs: [{'search': q} for q in qs]  # noqa: E731

# slug -> (family, domain, Wikipedia anchors). Anchors are empty for central-bank decisions, whose
# timelines come from BIS speeches (official_sources.json).
POLYMARKET = {
    # elections with busy election and opinion-polling pages
    'next-prime-minister-of-hungary': ('hungary-parliamentary-election-2026', 'political',
        T('2026 Hungarian parliamentary election', 'Opinion polling for the 2026 Hungarian parliamentary election')),
    'hungary-parliamentary-election-winner': ('hungary-parliamentary-election-2026', 'political',
        T('2026 Hungarian parliamentary election', 'Opinion polling for the 2026 Hungarian parliamentary election')),
    'portugal-presidential-election': ('portugal-presidential-election-2026', 'political',
        T('2026 Portuguese presidential election', 'Opinion polling for the 2026 Portuguese presidential election')),
    'slovenian-parliamentary-election-winner-791': ('slovenia-parliamentary-election-2026', 'political',
        T('2026 Slovenian parliamentary election', 'Opinion polling for the 2026 Slovenian parliamentary election')),
    'next-prime-minister-of-slovenia': ('slovenia-parliamentary-election-2026', 'political',
        T('2026 Slovenian parliamentary election')),
    'costa-rica-presidential-election': ('costa-rica-general-election-2026', 'political',
        T('2026 Costa Rican general election')),
    'costa-rica-legislative-assembly-election-winner': ('costa-rica-general-election-2026', 'political',
        T('2026 Costa Rican general election')),
    'tamil-nadu-legislative-assembly-election-winner': ('tamil-nadu-election-2026', 'political',
        T('2026 Tamil Nadu Legislative Assembly election')),
    'west-bengal-legislative-assembly-election-winner': ('west-bengal-election-2026', 'political',
        T('2026 West Bengal Legislative Assembly election')),
    'kerala-legislative-assembly-election-winner': ('kerala-election-2026', 'political',
        T('2026 Kerala Legislative Assembly election')),
    'assam-legislative-assembly-election-winner': ('assam-election-2026', 'political',
        T('2026 Assam Legislative Assembly election')),
    'scotland-parliamentary-election-winner': ('scottish-parliament-election-2026', 'political',
        T('2026 Scottish Parliament election', 'Opinion polling for the 2026 Scottish Parliament election')),
    'wales-parliamentary-election-winner': ('senedd-election-2026', 'political',
        T('2026 Senedd election', 'Opinion polling for the 2026 Senedd election')),
    'armenia-parliamentary-election-winner': ('armenia-parliamentary-election-2026', 'political',
        T('2026 Armenian parliamentary election')),
    'lebanon-parliamentary-election-winner': ('lebanon-general-election-2026', 'political',
        T('2026 Lebanese general election')),
    'next-japanese-prime-minister': ('japan-prime-minister-2026', 'political',
        S('2026 Japanese general election', 'Sanae Takaichi')),
    'who-will-win-the-lyon-mayoral-election': ('france-municipal-elections-2026', 'political',
        S('2026 Lyon municipal election', '2026 French municipal elections')),
    'marseille-mayor-election-winner': ('france-municipal-elections-2026', 'political',
        S('2026 Marseille municipal election', '2026 French municipal elections')),
    'zambia-presidential-election-winner-20260604205247322': ('target:30f874b7d86abfb0', 'political',
        T('2026 Zambian general election')),
    'los-angeles-mayoral-election-117': ('target:9d7af0dbc5a303b0', 'political',
        T('2026 Los Angeles mayoral election')),
    # politics and war, joining existing train families
    'us-x-venezuela-military-engagement-by': ('machado-venezuela-entry-june-2026', 'political',
        S('2025 United States military buildup in the Caribbean', 'Venezuela United States crisis 2026')),
    'us-forces-in-venezuela-by': ('machado-venezuela-entry-june-2026', 'political',
        S('Venezuela United States crisis 2026')),
    'russia-x-ukraine-ceasefire-by-june-30-2026': ('russia-ukraine-2026', 'political',
        T('Peace negotiations in the Russo-Ukrainian war (2022–present)')),
    'will-russia-capture-all-of-pokrovsk-by-september-30': ('russia-ukraine-2026', 'political',
        S('Pokrovsk offensive')),
    'will-russia-capture-all-of-huliaipole-by-february-28': ('russia-ukraine-2026', 'political',
        S('Battle of Huliaipole')),
    'will-china-blockade-taiwan-by-june-30': ('china-taiwan-2026', 'political',
        T('Cross-Strait relations')),
    'how-long-will-the-next-government-shutdown-last': ('us-government-shutdown-2026', 'political',
        S('2026 United States federal government shutdown')),
    'odds-trump-acquires-greenland-before-2027-hit-by-march-31': ('greenland-us-acquisition-2026', 'political',
        T('Proposals for the United States to acquire Greenland')),
    'trump-x-greenland-deal-signed-by-march-31': ('greenland-us-acquisition-2026', 'political',
        T('Proposals for the United States to acquire Greenland')),
    'will-kim-keon-hee-be-sentenced-to-prison-by-march-31': ('kim-keon-hee-trial-2026', 'political',
        T('Kim Keon-hee')),
    'pete-hegseth-out-as-secretary-of-defense-by-june-30': ('hegseth-early-departure-may-2026', 'political',
        T('Pete Hegseth')),
    'us-anti-cartel-ground-operation-in-mexico-by-march-31': ('us-mexico-cartel-operations-2026', 'political',
        S('United States military strikes Mexico cartels 2026')),
    'will-the-court-force-trump-to-refund-tariffs-2026-06-30': ('us-scotus-2026', 'political',
        S('Learning Resources v. Trump', 'Tariffs in the second Trump administration')),
    'who-will-be-confirmed-as-fed-chair': ('us-monetary-policy-2026', 'nonpolitical',
        T('Chair of the Federal Reserve', 'Kevin Warsh')),
    'jerome-powell-out-as-fed-chair-by': ('us-monetary-policy-2026', 'nonpolitical',
        T('Jerome Powell')),
    # awards and contests: pages are edited daily in the run-up
    'eurovision-winner-2026': ('eurovision-2026', 'nonpolitical', T('Eurovision Song Contest 2026')),
    'eurovision-2026-jury-winner': ('eurovision-2026', 'nonpolitical', T('Eurovision Song Contest 2026')),
    'eurovision-2026-top-5': ('eurovision-2026', 'nonpolitical', T('Eurovision Song Contest 2026')),
    'oscars-2026-best-picture-winner': ('academy-awards-2026', 'nonpolitical', T('98th Academy Awards')),
    'oscars-2026-best-actor-winner': ('academy-awards-2026', 'nonpolitical', T('98th Academy Awards')),
    'oscars-2026-best-actress-winner': ('academy-awards-2026', 'nonpolitical', T('98th Academy Awards')),
    'grammys-album-of-the-year-winner': ('grammy-awards-2026', 'nonpolitical', T('68th Annual Grammy Awards')),
    'grammys-song-of-the-year-winner': ('grammy-awards-2026', 'nonpolitical', T('68th Annual Grammy Awards')),
    'grammys-best-new-artist-winner': ('grammy-awards-2026', 'nonpolitical', T('68th Annual Grammy Awards')),
    'emmys-2026-outstanding-comedy-series': ('emmy-awards-2026', 'nonpolitical', T('78th Primetime Emmy Awards')),
    'emmys-2026-outstanding-variety-series': ('emmy-awards-2026', 'nonpolitical', T('78th Primetime Emmy Awards')),
    'next-james-bond-actor-635': ('james-bond-casting-2026', 'nonpolitical', T('Bond 26')),
    'will-drake-release-iceman-by': ('drake-iceman-2026', 'nonpolitical', S('Iceman Drake album')),
    # companies and technology with active pages
    'claude-5-released-by': ('claude-mythos-public-release-2026', 'nonpolitical', T('Claude (language model)')),
    'claude-4pt8-released-by': ('claude-mythos-public-release-2026', 'nonpolitical', T('Claude (language model)')),
    'gpt-5pt6-released-by': ('openai-model-releases-2026', 'nonpolitical', T('GPT-5', 'OpenAI')),
    'openais-astra-released-by-20260801214557729': ('openai-model-releases-2026', 'nonpolitical', T('OpenAI')),
    'which-company-has-best-ai-model-end-of-june': ('lmarena-leader-june-2026', 'nonpolitical',
        S('LMArena', 'Claude language model Anthropic')),
    'which-company-has-the-best-ai-model-end-of-march-751': ('lmarena-leader-march-2026', 'nonpolitical',
        S('LMArena', 'Claude language model Anthropic')),
    'paramount-acquires-warner-bros-discovery-by-june-30': ('warner-bros-discovery-acquisition-2026',
        'nonpolitical', T('Warner Bros. Discovery', 'Paramount Skydance')),
    'who-will-acquire-warner-bros-discovery': ('warner-bros-discovery-acquisition-2026', 'nonpolitical',
        T('Warner Bros. Discovery', 'Paramount Skydance')),
    'fannie-mae-ipo-closing-market-cap': ('fannie-freddie-ipo-2026', 'nonpolitical', T('Fannie Mae', 'Freddie Mac')),
    'freddie-mac-ipo-closing-market-cap': ('fannie-freddie-ipo-2026', 'nonpolitical', T('Freddie Mac', 'Fannie Mae')),
    'stripe-ipo-closing-market-cap': ('stripe-ipo-2026', 'nonpolitical', T('Stripe, Inc.')),
    'another-critical-cloudflare-incident-by-528': ('cloudflare-incidents-2026', 'nonpolitical', T('Cloudflare')),
    'how-many-tesla-deliveries-in-q1-2026': ('tesla-deliveries-q1-2026', 'nonpolitical', T('Tesla, Inc.')),
    'how-many-tesla-deliveries-in-q2-2026': ('tesla-deliveries-q2-2026', 'nonpolitical', T('Tesla, Inc.')),
    # central-bank decisions: BIS speeches (no Wikipedia anchor)
    'fed-decision-in-april': ('us-monetary-policy-2026', 'nonpolitical', []),
    'fed-decision-in-september-762': ('us-monetary-policy-2026', 'nonpolitical', []),
    'ecb-interest-rates-february-2026': ('ecb-february-5-2026-policy-decision', 'nonpolitical', []),
    'ecb-interest-rates-april-2026': ('ecb-april-30-2026-policy-decision', 'nonpolitical', []),
    'ecb-interest-rates-july-2026': ('ecb-july-23-2026-policy-decision', 'nonpolitical', []),
    'bank-of-england-decision-in-february': ('bank-of-england-february-2026-decision', 'nonpolitical', []),
    'bank-of-england-decision-in-march-712': ('bank-of-england-march-2026-decision', 'nonpolitical', []),
    'bank-of-england-decision-in-april': ('bank-of-england-april-2026-decision', 'nonpolitical', []),
    'bank-of-england-decision-in-june-221': ('bank-of-england-june-2026-decision', 'nonpolitical', []),
    'bank-of-england-decision-in-september-20260623013317237': ('bank-of-england-september-2026-decision',
                                                                'nonpolitical', []),
    'bank-of-brazil-decision-in-april': ('brazil-copom-2026-04-29-rate-decision', 'nonpolitical', []),
    'bank-of-brazil-decision-in-june': ('brazil-copom-2026-06-17-rate-decision', 'nonpolitical', []),
    'bank-of-brazil-decision-in-august': ('brazil-copom-2026-08-05-rate-decision', 'nonpolitical', []),
    'bank-of-brazil-decision-in-september-20260616232552895': ('brazil-copom-2026-09-16-rate-decision',
                                                               'nonpolitical', []),
    'bank-of-russia-decision-in-june': ('bank-of-russia-june-2026-decision', 'nonpolitical', []),
    'bank-of-russia-decision-in-july': ('bank-of-russia-july-2026-decision', 'nonpolitical', []),
    'bank-of-russia-decision-in-september-20260623013858993': ('bank-of-russia-september-2026-decision',
                                                               'nonpolitical', []),
    'bank-of-russia-decision-in-october-20260724021538830': ('bank-of-russia-october-2026-decision',
                                                             'nonpolitical', []),
    'bank-of-korea-decision-in-april-586': ('bank-of-korea-2026-04-rate-decision', 'nonpolitical', []),
    'bank-of-korea-decision-in-may': ('bank-of-korea-2026-05-rate-decision', 'nonpolitical', []),
    'bank-of-korea-decision-in-august': ('bank-of-korea-2026-08-27-rate-decision', 'nonpolitical', []),
    'bank-of-mexico-decision-in-march': ('banxico-2026-03-26-policy-decision', 'nonpolitical', []),
    'bank-of-mexico-decision-in-may': ('banxico-2026-05-07-policy-decision', 'nonpolitical', []),
    'bank-of-mexico-decision-in-august': ('banxico-2026-08-06-policy-decision', 'nonpolitical', []),
    'bank-of-mexico-decision-in-november': ('banxico-2026-11-05-policy-decision', 'nonpolitical', []),
    'reserve-bank-of-australia-decision-in-august': ('rba-august-2026-decision', 'nonpolitical', []),
    'reserve-bank-of-australia-decision-in-september-20260729163823': ('rba-september-2026-decision',
                                                                       'nonpolitical', []),
    'reserve-bank-of-new-zealand-decision-in-october-20260729164521': ('rbnz-october-2026-decision',
                                                                       'nonpolitical', []),
    'bank-of-canada-decision-in-april': ('bank-of-canada-april-29-2026-rate-decision', 'nonpolitical', []),
    'bank-of-colombia-decision-in-march': ('colombia-banrep-2026-03-rate-decision', 'nonpolitical', []),
    'central-bank-of-colombia-decision-in-april': ('colombia-banrep-2026-04-rate-decision', 'nonpolitical', []),
}
# BIS byline regex per central bank, for new central-bank families (official_sources.json)
BIS_MATCH = {
    'ecb-': 'European Central Bank|\\bECB\\b', 'bank-of-england-': 'Bank of England',
    'brazil-copom-': 'Central Bank of Brazil|Banco Central do Brasil', 'bank-of-russia-':
    'Bank of Russia|Central Bank of the Russian Federation', 'bank-of-korea-': 'Bank of Korea',
    'colombia-banrep-': 'Central Bank of Colombia|Banco de la Rep[uú]blica',
    'banxico-': 'Bank of Mexico|Banco de M[eé]xico|Banxico',
}


def existing_families():
    fam = {}
    for split in ('train', 'validation', 'test'):
        for l in open(ROOT / f'training_data/simple_forecasting_v1/verification/{split}.jsonl'):
            r = json.loads(l)
            fam.setdefault(r['family'], split)
    for e in json.load(open(DIR / 'validation_extension.json'))['events']:
        fam.setdefault(e['family'], 'validation')
    return fam


def gamma_event(slug):
    out = subprocess.run(['curl', '-s', '--compressed', '-m', '60', 'https://gamma-api.polymarket.com/events?'
                          + urllib.parse.urlencode({'slug': slug})], capture_output=True).stdout
    try:
        return [e for e in json.loads(out) if e['slug'] == slug][0]
    except Exception:
        return None


def best_market(ev, split, family, domain, anchors):
    best = None
    for m in ev.get('markets', []):
        ends = [sc.utc(m[k]) for k in ('endDate', 'closedTime') if m.get(k)]
        if not ends or not m.get('conditionId'):
            continue
        end = min(ends)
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
        best = (mid, {
            'event_key': f"polymarket:{m['conditionId']}", 'split': split, 'domain': domain, 'family': family,
            'subject': ev['title'], 'polymarket_slug': ev['slug'], 'question': m['question'],
            'rules_primary': m.get('description', ''), 'market_open_utc': opened.isoformat(),
            'close_utc': end.isoformat(), 'decisive_bound_utc': bound.isoformat(),
            'window_start_utc': window_start.isoformat(), 'anchors': anchors,
            'checkpoints': [{'as_of_utc': c['as_of'].isoformat(), 'crowd_probability': c['crowd'],
                             'crowd_observed_at_utc': c['crowd_observed_at'].isoformat()} for c in cps]},
                {'outcome_prices': json.loads(m.get('outcomePrices') or '[]'),
                 'outcomes': json.loads(m.get('outcomes') or '[]')})
    return best


def main():
    fam_split = existing_families()
    taken = set()
    for split in ('train', 'validation', 'test'):
        for l in open(ROOT / f'training_data/simple_forecasting_v1/verification/{split}.jsonl'):
            taken.add(json.loads(l)['event_key'])
    taken |= {e['event_key'] for e in json.load(open(DIR / 'validation_extension.json'))['events']}
    chosen, labels, per_family, log = [], {}, {}, []
    for slug, (family, domain, anchors) in POLYMARKET.items():
        split = fam_split.get(family, 'train')
        if split != 'train':
            log.append((slug, f'skipped: family {family} is in {split}'))
            continue
        if per_family.get(family, 0) >= MAX_PER_FAMILY:
            log.append((slug, 'skipped: family cap'))
            continue
        ev = gamma_event(slug)
        if not ev:
            log.append((slug, 'not found'))
            continue
        best = best_market(ev, split, family, domain, anchors)
        if not best or best[1]['event_key'] in taken:
            log.append((slug, 'not eligible' if not best else 'already used'))
            continue
        chosen.append(best[1])
        labels[best[1]['event_key']] = best[2]
        taken.add(best[1]['event_key'])
        per_family[family] = per_family.get(family, 0) + 1
        log.append((slug, f'eligible ({family})'))
        print(slug, 'eligible', flush=True)
    for slug, msg in log:
        if not msg.startswith('eligible'):
            print(slug, msg)
    out = {'description': __doc__.split('\n\n')[0] + ' See find_expansion_events.py for the rules.', 'events': chosen}
    (DIR / 'expansion_events.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n')
    (DIR / 'expansion_labels_DO_NOT_PROMPT.json').write_text(json.dumps(labels, indent=1) + '\n')
    # official-release mapping for new central-bank families
    src = json.load(open(DIR / 'official_sources.json'))
    for e in chosen:
        if e['anchors'] or e['family'] in src['map']:
            continue
        for prefix, rx in BIS_MATCH.items():
            if e['family'].startswith(prefix):
                src['map'][e['family']] = {'sources': ['bis'], 'match': rx}
    (DIR / 'official_sources.json').write_text(json.dumps(src, indent=1) + '\n')
    print(len(chosen), 'events,', len({e['family'] for e in chosen}), 'families,',
          len({e['family'] for e in chosen} - set(fam_split)), 'new')


if __name__ == '__main__':
    main()
