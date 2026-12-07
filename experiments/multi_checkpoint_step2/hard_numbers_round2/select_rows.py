"""Round 2 hard numbers: every checkpoint of the numeric-target events not covered in round 1.

Numeric target = the question resolves on a published number crossing a threshold, a central-bank rate
decision, or a market price/rank. Event-type questions (launches, deals, IPOs, index additions, product
releases) are excluded. Writes rows.jsonl (with labels left out) and parts/<group>.txt for the gatherers.
"""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
CPS = os.path.join(ROOT, 'training_data/multi_checkpoint_v1/full/checkpoints.jsonl')
INPUTS = os.path.join(ROOT, 'training_data/simple_forecasting_v1/verification/event_inputs.jsonl')
ROUND1 = os.path.join(HERE, '../hard_numbers_inputs/checkpoint_key.json')

EXCLUDE_FAMILIES = ('higher-tier-ai-subscription', 'anthropic-pentagon', 'spacex-ipo', 'apple-foldable',
                    'bloom-energy-sp500', 'gemini-four', 'rocket-lab-neutron', 'spacex-starship')
GROUPS = [
    ('us_macro', r'us-(cpi|pce|payrolls|unemployment|core-inflation)'),
    ('fed', r'us-monetary-policy'),
    ('central_banks', r'bank-of|ecb-|rba-|reserve-bank|czech-national|monetary-policy-2026:'),
    ('companies', r'amazon|rivian|lemonade|tesla|coreweave'),
    ('markets', r'gold|aaa-gasoline|wti|nvidia|solana|china-eia'),
    ('other', r'measles|metr|lmarena'),
]


def main():
    covered = {v['event_key'] for v in json.load(open(ROUND1, encoding='utf-8')).values() if v.get('numeric')}
    inputs = {}
    for line in open(INPUTS, encoding='utf-8'):
        r = json.loads(line)
        inputs[r['event_key']] = r
    rows, k = [], 0
    for line in open(CPS, encoding='utf-8'):
        c = json.loads(line)
        if c['domain'] != 'nonpolitical' or c['event_key'] in covered or c['family'].startswith(EXCLUDE_FAMILIES):
            continue
        group = next((g for g, p in GROUPS if re.search(p, c['family'])), None)
        if group is None:
            raise SystemExit('unclassified family ' + c['family'])
        k += 1
        rows.append(dict(id='n%03d' % k, group=group, checkpoint_id=c['checkpoint_id'], event_key=c['event_key'],
                         family=c['family'], split=c['split'], position=c['position'], of=c['of'],
                         as_of_utc=c['as_of_utc'], crowd_probability=c['crowd_probability'],
                         crowd_observed_at_utc=c['crowd_observed_at_utc'], input=c['input'],
                         question=inputs[c['event_key']]['question'],
                         resolution_criteria=inputs[c['event_key']]['resolution_criteria']))
    with open(os.path.join(HERE, 'rows.jsonl'), 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    os.makedirs(os.path.join(HERE, 'parts'), exist_ok=True)
    by = collections.defaultdict(list)
    for r in rows:
        by[r['group']].append(r)
    for g, rr in by.items():
        rr.sort(key=lambda r: (r['event_key'], r['crowd_observed_at_utc']))
        with open(os.path.join(HERE, 'parts', g + '.txt'), 'w', encoding='utf-8') as f:
            for r in rr:
                crit = ' '.join(r['resolution_criteria'].split())[:600]
                f.write('%s | %s | %s | RULES: %s\n' % (r['id'], r['crowd_observed_at_utc'][:16], r['question'], crit))
    print({g: (len(rr), len({r['event_key'] for r in rr})) for g, rr in by.items()}, len(rows),
          collections.Counter(r['split'] for r in rows))


if __name__ == '__main__':
    main()
