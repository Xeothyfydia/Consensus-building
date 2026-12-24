"""Even out the category mix of the multi-checkpoint splits (Dec 3 2026).

Families from the single-cutoff dataset keep their split. Families added for the multi-checkpoint set
(validation_extension.json, expansion_events.json) are "flexible": this script assigns each usable flexible
family to the split whose share of that family's category is furthest below target. Assignment uses only
the family's category, its subject group and whether its timeline is usable (3+ checkpoints with 5+
entries). It never looks at outcomes, crowd accuracy or model results.

Restrictions (so results other threads already scored stay valid): validation-extension families may stay
in validation or move to train, never to test; expansion batch 1 families stay in train; only batch 2
families (split 'unassigned') can go anywhere. A family assigned in an earlier balancing round ("balanced": true) stays put. Every move is written to
split_moves.json (latest round; earlier rounds are in git history).

Targets: each split should have the pooled category shares (over all usable families), with train holding
about half of the usable families and validation and test about a quarter each.
Subject groups: a flexible family whose subject group (for example Tesla, OpenAI, the Bank of England)
has fixed families in exactly one split goes to that split, and flexible families of one group stay
together, so related subjects do not cross splits (groups whose fixed families already span splits, such
as Bank of Canada decisions, are not constrained).

Usage: python3 build_multi_checkpoint_pilot.py --set full && python3 balance_splits.py --write
       && python3 build_multi_checkpoint_pilot.py --set full
Writes the split field in validation_extension.json and expansion_events.json, family_categories.json
and prints the category table before and after.
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIR = ROOT / 'training_data/multi_checkpoint_v1'
SPLITS = ('train', 'validation', 'test')
SIZE = {'train': 0.5, 'validation': 0.25, 'test': 0.25}

# category rules, first match wins (family names; target:<hash> families listed by hash)
RULES = [
    ('central_banks', r'bank-of|banxico|ecb-|rba-|rbnz|reserve-bank|copom|czech-national|riksbank|magyar|'
                      r'monetary-policy|national-bank|bangko|pboc|central-bank|swiss-national|boi-may|banrep|'
                      r'bank-indonesia|bank-of-thailand|south-african-reserve|eaf87bf16da1d36d'),
    ('macro_data', r'us-cpi|us-pce|payrolls|unemployment|gdp|core-inflation|household-debt|housing-starts|'
                   r'new-home-sales|existing-home|jolts|retail-sales|producer-price|ism-|cpi-|employment-cost|'
                   r'jobless|challenger|inflation|lei-|recession|tariff-revenue'),
    ('markets_commodities', r'gasoline|wti|brent|gold|silver|market-cap|equity-cap|largest-company|solana|'
                            r'bitcoin|ether|vix|treasury|spy-|diesel|petroleum|fair-plan|nfci|mba-|pmms|usdt|'
                            r'electricity|chicken|housing-listings|tsa-|suez|panama|cat-bond|china-eia|'
                            r'richest-person|gpu-rental'),
    ('culture_awards', r'eurovision|emmy|grammy|academy|actor-awards|oscar|fields-medal|gta|half-life|bond|'
                       r'drake|nobel|billboard|pope|melodifestivalen|sanremo|box-office'),
    ('elections', r'election|elections|midterms|primary|leadership|referend|question-3|proposition|amendment|'
                  r'mayor|chief-minister|government-formation|1df40c0aca5f8ad8|f7f5a115ada9824e|'
                  r'6b0dbca54468770d|9d7af0dbc5a303b0|bdc1f882b05df717|6bfba2ec38a5313c|d5a13a03856cde6d|'
                  r'fa146f0856c841de|17cdfaf7681d8126|30f874b7d86abfb0|bc02dad7d19f8cea|6be3b77f5cd17e42'),
    ('geopolitics', r'russia|ukraine|iran|israel|taiwan|venezuela|cartel|caatsa|117cf020e8459aaf|greenland|'
                    r'putin|zelenskyy|china-|palestinian|658ff48997b9350e|0ae8f1477f6e066f|bosnia|usmca|'
                    r'tariff-agreement|trade-agreement|schengen|rocha|cambodia|board-of-peace|abraham|nigeria|'
                    r'xi-state-visit|opec'),
    ('government_politics', r'.*(cabinet|scotus|hegseth|kash-patel|ice-removals|epstein|emergency|fcc|'
                            r'shutdown|doj|sdny|census|santos|doge|kim-keon|presidential-tenure|premiership|'
                            r'le-pen|massie|omar|mamdani|renee|monsanto|senate-banking|netanyahu|pelosi|'
                            r'save-america|impeachment|gas-tax|jones-act|lincoln-memorial|data-center-grid)|'
                            r'target:(fa5e3089e0ad8b57|4a6de30f567045b8|116d0121102557a0|94f5e01c81045628|'
                            r'9b1762be3b07fb1f|7f6c7fbd047233d8|d9d8d92f8876cc27|b9b00f53bd715e55|'
                            r'02c4c5372f564e44|24fa795e16290708|84cb6e036a31461e|a007be27ffa1c470|'
                            r'eba3414756e28573|558089059ad66de0)|uk-politics|uk-terrorism|uk-x-online'),
    ('companies_tech', r'.'),
]
GROUPS = {
    'tesla': r'^tesla-', 'openai': r'openai|sam-altman|chatgpt', 'apple': r'^apple-', 'spacex': r'spacex|starship',
    'anthropic': r'claude|anthropic|humanitys-last-exam', 'nvidia': r'nvidia|largest-company|global-equity',
    'lmarena': r'lmarena', 'ecb': r'^ecb-|eurozone-gdp|germany-gdp|eaf87bf16da1d36d',
    'boe': r'bank-of-england|uk-gdp', 'boj': r'bank of japan|japan-gdp',
    'fed': r'us-monetary|us-gdp|us-real-gdp|us-recession', 'boc': r'bank-of-canada', 'rba': r'^rba-',
    'bok': r'bank-of-korea', 'boi': r'bank-of-israel', 'rbi': r'reserve-bank-of-india', 'banxico': r'banxico',
    'tariffs': r'tariff', 'song-contests': r'eurovision|melodifestivalen|sanremo',
    'screen-awards': r'academy|actor-awards|emmy|grammy', 'gta': r'gta', 'xai': r'xai|grok',
    'bank-of-russia': r'bank-of-russia', 'israel': r'israel|netanyahu|abraham|board-of-peace|iran',
    'venezuela': r'venezuela|machado', 'google': r'gemini|google', 'sp500': r'sp500|bloom-energy',
    'suez': r'suez', 'treasury': r'treasury', 'china-gdp': r'china-gdp', 'north-korea': r'north-korea|658ff48997b9350e',
    'denaturalization': r'denaturaliz|02c4c5372f564e44', 'epstein': r'epstein', 'canada': r'canada', 'serbia': r'serbia|vucic', 'le-pen': r'le-pen',
}


def category(family):
    for cat, rx in RULES:
        if re.search(rx, family):
            return cat


def group(family):
    for g, rx in GROUPS.items():
        if re.search(rx, family):
            return g
    return None


def usable_families():
    by = collections.defaultdict(list)
    for l in open(DIR / 'full/checkpoints.jsonl'):
        r = json.loads(l)
        by[r['event_key']].append(r)
    fams = collections.defaultdict(int)
    for rs in by.values():
        if sum(len(x['visible_entry_ids']) >= 5 for x in rs) >= 3:
            fams[rs[0]['family']] += 1
    return fams


def table(split_of, usable, title):
    counts = {s: collections.Counter() for s in SPLITS}
    for f in usable:
        if split_of.get(f) in counts:
            counts[split_of[f]][category(f)] += 1
    cats = sorted({c for s in SPLITS for c in counts[s]})
    print(f'\n{title} (usable families per category, share of the split)')
    print('category'.ljust(22) + ''.join(f'{s:>18}' for s in SPLITS))
    for c in cats:
        print(c.ljust(22) + ''.join(
            f'{counts[s][c]:>9} ({100 * counts[s][c] / max(1, sum(counts[s].values())):3.0f}%)' for s in SPLITS))
    print('total'.ljust(22) + ''.join(f'{sum(counts[s].values()):>18}' for s in SPLITS))
    return counts


def main():
    fixed = {}
    for s in SPLITS:
        for l in open(ROOT / f'training_data/simple_forecasting_v1/verification/{s}.jsonl'):
            fixed.setdefault(json.loads(l)['family'], s)
    files = [DIR / 'validation_extension.json', DIR / 'expansion_events.json']
    docs = [json.load(open(p)) for p in files]
    current = dict(fixed)
    flexible = set()
    allowed = {}
    for p, d in zip(files, docs):
        for e in d['events']:
            if e['family'] not in fixed:
                flexible.add(e['family'])
                current[e['family']] = e['split']
                # Other threads already scored or tuned on the validation extension (cross-validation over
                # train+validation) and on expansion batch 1 (as fresh train rows). Those families must not
                # move into test (or batch 1 out of train), so earlier results stay valid.
                if e['split'] in SPLITS and e.get('balanced'):
                    ok = {e['split']}  # assigned in an earlier balancing round: stays put
                elif p.name == 'validation_extension.json':
                    ok = {'validation', 'train'}
                elif e.get('batch', 1) == 1:
                    ok = {'train'}
                else:
                    ok = set(SPLITS)
                allowed[e['family']] = allowed.get(e['family'], ok) & ok
    usable = usable_families()
    table(current, usable, 'Before')

    # pooled category shares over all usable families
    pooled = collections.Counter(category(f) for f in usable)
    total = sum(pooled.values())
    share = {c: n / total for c, n in pooled.items()}
    fixed_groups = collections.defaultdict(set)
    for f, s in fixed.items():  # all fixed families, usable or not: related subjects must not cross splits
        if group(f):
            fixed_groups[group(f)].add(s)
    group_split = {g: next(iter(v)) for g, v in fixed_groups.items() if len(v) == 1}
    split_of = {f: s for f, s in fixed.items()}
    counts = {s: collections.Counter() for s in SPLITS}
    for f in usable:
        if f in fixed:
            counts[fixed[f]][category(f)] += 1
    # rarest categories first, then by name, so the order is deterministic
    order = sorted((f for f in flexible if f in usable), key=lambda f: (pooled[category(f)], f))
    for f in order:
        c, g = category(f), group(f)
        options = [x for x in SPLITS if x in allowed[f]]
        if g and g in group_split and group_split[g] in options:
            s = group_split[g]
        elif g and g in group_split or len(options) == 1:
            s = current[f] if current[f] in options else options[0]
        else:
            def deficit(s):
                return share[c] * SIZE[s] * total - counts[s][c], SIZE[s] * total - sum(counts[s].values())
            s = max(options, key=deficit)
        split_of[f] = s
        counts[s][c] += 1
        if g and g not in fixed_groups:
            group_split.setdefault(g, s)  # later flexible families of this group follow the first one
    for f in flexible:
        split_of.setdefault(f, 'train')  # unusable flexible families: train (they add no checkpoints)
    table(split_of, usable, 'After')
    moved = sorted((f, current.get(f), split_of[f]) for f in flexible if current.get(f) != split_of[f] and f in usable)
    print('\nflexible families moved:', len(moved))
    for f, a, b in moved:
        print(f'  {f}: {a} -> {b}')

    import sys
    if '--write' not in sys.argv:
        print('dry run: pass --write to save the splits')
        return
    for p, d in zip(files, docs):
        for e in d['events']:
            if e['family'] in flexible:
                e['split'] = split_of[e['family']]
                e['balanced'] = True
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    (DIR / 'split_moves.json').write_text(json.dumps({
        'description': 'Families whose split balance_splits.py changed (Dec 3 2026): family, old split, new split. '
                       'Single-cutoff families never move; validation-extension families may only move to train; '
                       'expansion batch 1 stays in train; batch 2 families start unassigned.',
        'moves': [{'family': f, 'from': a, 'to': b} for f, a, b in moved]}, indent=1) + '\n')
    cats = {f: category(f) for f in sorted(set(split_of) | set(usable))}
    (DIR / 'family_categories.json').write_text(json.dumps(
        {'description': 'Category per family, from the rules in balance_splits.py.', 'families': cats},
        indent=1, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
