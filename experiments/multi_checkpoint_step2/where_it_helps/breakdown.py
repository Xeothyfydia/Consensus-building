"""Where did the blinded Claude hard-number forecasts beat the crowd, and where not? (Dec 3 2026, after scoring.)

All 550 hard-number rows from rounds 1-3 (same rows as ../../small_model_hard_numbers/inputs.jsonl).
Event-weighted Brier difference (hard numbers minus crowd, negative = better), family bootstrap, by topic,
by crowd price band, by checkpoint position and per event; plus how often 2+ point moves went the right way.
Descriptive, not pre-registered: slices were chosen after the scores were known.

python -X utf8 breakdown.py   -> breakdown.json
"""
import collections
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SM = os.path.join(HERE, '..', '..', 'small_model_hard_numbers')
sys.path.insert(0, SM)
import score as sc  # noqa: E402
s1 = sc.s1

TOPIC_BY_FAMILY = {  # round-1 families and round-2 'other'/'markets' groups, by what the question measures
    'us-monetary-policy-2026': 'Fed rate decisions',
    'us-cpi-october-2026': 'US macro releases', 'us-real-gdp-q3-2026': 'US macro releases',
    'uber-q3-2026-trips': 'Company reported figures', 'spotify-q3-2026-monthly-active-users': 'Company reported figures',
    'reddit-q3-2026-daily-active-uniques': 'Company reported figures',
    'wti-front-month-june-close-2026': 'Market prices', 'silver-futures-june-2026': 'Market prices',
    'aaa-gasoline-november-3-2026': 'Market prices',
    'us-midterms-2026': 'Political counts', 'epstein-files-transparency-act-ii-discharge-petition-2026': 'Political counts',
    'russia-ukraine-2026': 'Political counts', 'ice-removals-fy2026': 'Government statistics',
    'california-fair-plan-sept-2026': 'Government statistics',
    'public-health-measles-2026': 'Government statistics',
    'lmarena-leader-october-2026': 'AI benchmarks', 'lmarena-leader-june-2026': 'AI benchmarks',
    'lmarena-leader-march-2026': 'AI benchmarks', 'metr-80-percent-task-horizon-2026': 'AI benchmarks',
    'tesla-deliveries-q1-2026': 'Company reported figures', 'tesla-deliveries-q2-2026': 'Company reported figures',
}
TOPIC_BY_GROUP = {'central_bank': 'Other central banks', 'central_banks': 'Other central banks',
                  'fed': 'Fed rate decisions', 'us_macro': 'US macro releases', 'markets': 'Market prices',
                  'companies': 'Company reported figures'}


def topic(m):
    return TOPIC_BY_FAMILY.get(m['family']) or TOPIC_BY_GROUP[m['group']]


def main():
    inp = {r['id']: r for r in sc.jsonl(os.path.join(SM, 'inputs.jsonl'))}
    meta = {r['id']: r for r in sc.jsonl(os.path.join(SM, 'meta.jsonl'))}
    y = sc.labels(meta.values())
    cl = sc.claude_forecasts()
    rows = []
    for i, r in inp.items():
        m = meta[i]
        rows.append(dict(id=i, event=m['event_key'], family=m['family'], domain=m['domain'], position=m['position'],
                         of=m['of'], topic=topic(m), y=y[i], p=r['crowd_probability_yes'], hn=cl[i],
                         question=r['input'].split('\n')[0].replace('Question: ', '')))

    def blk(rr):
        c = collections.Counter(r['event'] for r in rr)
        for r in rr:
            r['n_cp'] = c[r['event']]
        crowd = np.array([r['p'] for r in rr]); hn = np.array([r['hn'] for r in rr])
        yy = np.array([r['y'] for r in rr])
        up, down = hn - crowd >= 0.02, crowd - hn >= 0.02
        moved = up | down
        right = np.where(up, yy == 1, yy == 0)[moved]
        out = dict(rows=len(rr), events=len(c), families=len({r['family'] for r in rr}),
                   crowd=s1.ev_brier(rr, crowd), hard_numbers=s1.ev_brier(rr, hn),
                   moved=int(moved.sum()), moved_right=int(right.sum()),
                   mean_abs_move=float(np.abs(hn - crowd).mean()))
        out['diff'] = out['hard_numbers'] - out['crowd']
        if out['families'] >= 3:
            b = s1.family_bootstrap(rr, hn, crowd)
            out['ci95'], out['share_better'] = b['ci95'], b['share_a_better']
        return out

    res = {'all': blk([dict(r) for r in rows])}
    res['by_topic'] = {t: blk([dict(r) for r in rows if r['topic'] == t]) for t in sorted({r['topic'] for r in rows})}
    bands = [(0, .1, 'crowd under 10%'), (.1, .3, '10-30%'), (.3, .7, '30-70%'), (.7, .9, '70-90%'), (.9, 1.01, 'over 90%')]
    res['by_crowd_band'] = {name: blk([dict(r) for r in rows if lo <= r['p'] < hi]) for lo, hi, name in bands}
    res['by_position'] = {
        'first': blk([dict(r) for r in rows if r['position'] == 1]),
        'middle': blk([dict(r) for r in rows if 1 < r['position'] < r['of']]),
        'last': blk([dict(r) for r in rows if r['position'] == r['of']])}
    ev = []
    for e in sorted({r['event'] for r in rows}):
        rr = [r for r in rows if r['event'] == e]
        d = float(np.mean([(r['hn'] - r['y']) ** 2 - (r['p'] - r['y']) ** 2 for r in rr]))
        ev.append(dict(event=e, question=rr[0]['question'], topic=rr[0]['topic'], rows=len(rr), y=rr[0]['y'],
                       crowd_mean=float(np.mean([r['p'] for r in rr])), hn_mean=float(np.mean([r['hn'] for r in rr])),
                       diff=d))
    ev.sort(key=lambda x: x['diff'])
    res['events_best'] = ev[:10]
    res['events_worst'] = ev[::-1][:10]
    res['event_counts'] = dict(better=sum(x['diff'] < -1e-9 for x in ev), worse=sum(x['diff'] > 1e-9 for x in ev),
                               same=sum(abs(x['diff']) <= 1e-9 for x in ev))
    # share of the total gain from the 5 best events
    tot = sum(x['diff'] for x in ev)
    res['gain_share_top5'] = sum(x['diff'] for x in ev[:5]) / tot if tot else None
    json.dump(res, open(os.path.join(HERE, 'breakdown.json'), 'w', encoding='utf-8'), indent=1)

    def line(name, b):
        ci = f" [{b['ci95'][0]:+.4f}, {b['ci95'][1]:+.4f}] {b['share_better']:.0%}" if 'ci95' in b else ''
        print(f"{name:<26} rows {b['rows']:>3} ev {b['events']:>3} fam {b['families']:>3} crowd {b['crowd']:.4f} "
              f"hn {b['hard_numbers']:.4f} diff {b['diff']:+.4f}{ci} moved {b['moved']} right {b['moved_right']}")
    line('all', res['all'])
    for k in ('by_topic', 'by_crowd_band', 'by_position'):
        print('--', k)
        for t, b in sorted(res[k].items(), key=lambda kv: kv[1]['diff'] if k == 'by_topic' else 0):
            line(t, b)
    print('-- events', res['event_counts'], 'top-5 share of net gain', res['gain_share_top5'])
    for x in res['events_best'] + [None] + res['events_worst']:
        if x is None:
            print('   ...worst:'); continue
        print(f"   {x['diff']:+.4f} {x['topic'][:14]:<14} y={x['y']} crowd {x['crowd_mean']:.2f} hn {x['hn_mean']:.2f} {x['question'][:90]}")


if __name__ == '__main__':
    main()
