"""Score round 3 (fresh holdout: 28 central-bank events, plus round 3b = 4 numeric Wikipedia-based events
(Tesla Q1/Q2 deliveries, LMArena March/June), added before any forecast existed). Pre-registered.

Primary: blinded hard-number forecast vs crowd, event-weighted Brier, family bootstrap (families as
assigned by the timelines thread), all 136 rows. Secondary: halfway rule; rows with vs without timeline.
Labels: expansion_labels_DO_NOT_PROMPT.json at 8cf54e8 (Polymarket outcome_prices; Yes = outcome_prices[0] == '1').

python -X utf8 score_round3.py FORECASTS_DIR
"""
import collections
import glob
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../multi_checkpoint_step1'))
import run_step1 as s1  # noqa: E402


def main(fdir):
    lab = json.loads(subprocess.run(['git', 'show', '8cf54e8:training_data/multi_checkpoint_v1/expansion_labels_DO_NOT_PROMPT.json'],
                                    cwd=HERE, capture_output=True, text=True, check=True).stdout)
    f = {}
    for p in sorted(glob.glob(os.path.join(fdir, 'batch_*.jsonl'))):
        for line in open(p, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                f[r['id']] = r
    rows = []
    lines = open(os.path.join(HERE, 'rows.jsonl'), encoding='utf-8').read().splitlines()
    if os.path.exists(os.path.join(HERE, 'rows_wiki.jsonl')):
        lines += open(os.path.join(HERE, 'rows_wiki.jsonl'), encoding='utf-8').read().splitlines()
    for line in lines:
        r = json.loads(line)
        L = lab[r['event_key']]
        yes = float(L['outcome_prices'][L['outcomes'].index('Yes')])
        if yes not in (0.0, 1.0):
            raise SystemExit('unresolved label ' + r['event_key'])
        rows.append(dict(id=r['id'], event=r['event_key'], family=r['family'], domain=r['domain'], y=int(yes),
                         p=r['crowd_probability'], L=s1.logit(r['crowd_probability']), position=r['position'], of=r['of'],
                         hn=float(f[r['id']]['probability']), has_timeline=r['has_timeline'],
                         rec=bool(f[r['id']].get('recognised_outcome'))))
    c = collections.Counter(r['event'] for r in rows)
    for r in rows:
        r['n_cp'] = c[r['event']]
    out = {}

    def block(rr):
        cr = np.array([r['p'] for r in rr]); h = np.array([r['hn'] for r in rr])
        half = s1.sigmoid(np.array([(r['L'] + s1.logit(r['hn'])) / 2 for r in rr]))
        return dict(n=len(rr), events=len({r['event'] for r in rr}), families=len({r['family'] for r in rr}),
                    crowd=s1.ev_brier(rr, cr), hard_numbers=s1.ev_brier(rr, h), halfway=s1.ev_brier(rr, half),
                    hn_vs_crowd=s1.family_bootstrap(rr, h, cr), halfway_vs_crowd=s1.family_bootstrap(rr, half, cr),
                    moved=int(sum(abs(a - b) > 1e-9 for a, b in zip(h, cr))))
    out['all'] = block(rows)
    out['with_timeline'] = block([r for r in rows if r['has_timeline']])
    out['without_timeline'] = block([r for r in rows if not r['has_timeline']])
    out['central_banks'] = block([r for r in rows if r['id'].startswith('c')])
    if any(r['id'].startswith('w') for r in rows):
        out['wiki_numeric'] = block([r for r in rows if r['id'].startswith('w')])
    out['recognised'] = sum(r['rec'] for r in rows)
    json.dump(out, open(os.path.join(HERE, 'score_round3.json'), 'w'), indent=1)
    for k, b in out.items():
        if isinstance(b, dict):
            print('%-16s n=%3d ev=%2d fam=%2d moved=%3d crowd %.4f hn %.4f half %.4f hn-crowd %+.4f [%+.4f,%+.4f] %.0f%% half-crowd %+.4f [%+.4f,%+.4f]' % (
                k, b['n'], b['events'], b['families'], b['moved'], b['crowd'], b['hard_numbers'], b['halfway'],
                b['hn_vs_crowd']['diff'], *b['hn_vs_crowd']['ci95'], 100 * b['hn_vs_crowd']['share_a_better'],
                b['halfway_vs_crowd']['diff'], *b['halfway_vs_crowd']['ci95']))
    print('recognised', out['recognised'])


if __name__ == '__main__':
    main(sys.argv[1])
