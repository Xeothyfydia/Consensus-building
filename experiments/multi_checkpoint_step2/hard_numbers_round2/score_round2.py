"""Score round-2 hard-number forecasts (pre-registered before any forecast was read, Dec 3 2026).

Primary test: on the 310 round-2 rows, the blinded hard-number forecast vs the crowd, event-weighted Brier,
family bootstrap, reported for train and test separately (validation has 5 rows, reported only pooled).
Secondary: halfway rule (logit average of forecast and crowd); round 1 + round 2 pooled (394 rows);
the whole checkpoint set with "hard numbers where present, else crowd" (overall, political, nonpolitical,
event-weighted, family-weighted).

python -X utf8 score_round2.py FORECASTS_DIR
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../multi_checkpoint_step1'))
import run_step1 as s1  # noqa: E402


def load_forecasts(fdir):
    out = {}
    for p in sorted(glob.glob(os.path.join(fdir, 'batch_*.jsonl'))):
        for line in open(p, encoding='utf-8'):
            if line.strip():
                r = json.loads(line)
                out[r['id']] = r
    return out


def main(fdir):
    rows2 = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(HERE, 'rows.jsonl'), encoding='utf-8')}
    f2 = load_forecasts(fdir)
    missing = sorted(set(rows2) - set(f2))
    key1 = json.load(open(os.path.join(HERE, '../hard_numbers_inputs/checkpoint_key.json'), encoding='utf-8'))
    hn = {}
    for line in open(os.path.join(HERE, '../hard_numbers_inputs/hard_numbers_forecasts.jsonl'), encoding='utf-8'):
        r = json.loads(line)
        hn[key1[r['id']]['checkpoint_id']] = (float(r['probability']), 1, bool(r.get('recognised_outcome')))
    for rid, r in f2.items():
        hn[rows2[rid]['checkpoint_id']] = (float(r['probability']), 2, bool(r.get('recognised_outcome')))
    allrows = s1.load_rows()
    out = {'missing_round2_ids': missing, 'recognised_round2': sum(v[2] for v in hn.values() if v[1] == 2),
           'moved_round2': sum(abs(v[0] - next(r['p'] for r in allrows if r['checkpoint_id'] == c)) > 1e-9
                               for c, v in hn.items() if v[1] == 2)}

    def subset(rnd):
        rr = [dict(r) for r in allrows if r['checkpoint_id'] in hn and hn[r['checkpoint_id']][1] in rnd]
        import collections
        c = collections.Counter(r['event'] for r in rr)
        for r in rr:
            r['n_cp'] = c[r['event']]
            r['hn'] = hn[r['checkpoint_id']][0]
        return rr

    def block(rr):
        if not rr:
            return None
        crowd = np.array([r['p'] for r in rr])
        f = np.array([r['hn'] for r in rr])
        half = s1.sigmoid(np.array([(r['L'] + s1.logit(r['hn'])) / 2 for r in rr]))
        sc = lambda p: {k: v for k, v in s1.scores(rr, p).items() if k != 'by_position'}
        return {'crowd': sc(crowd), 'hard_numbers': sc(f), 'halfway': sc(half),
                'hn_vs_crowd': s1.family_bootstrap(rr, f, crowd),
                'halfway_vs_crowd': s1.family_bootstrap(rr, half, crowd)}

    r2 = subset({2})
    out['round2'] = {sp: block([r for r in r2 if r['split'] == sp]) for sp in ('train', 'test')}
    out['round2']['all'] = block(r2)
    both = subset({1, 2})
    out['pooled'] = {sp: block([r for r in both if r['split'] == sp]) for sp in ('train', 'test')}
    out['pooled']['all'] = block(both)
    # whole checkpoint set: hard numbers where present, else crowd
    for name, sel in (('usable', lambda r: r['usable']), ('all', lambda r: True)):
        rr = [r for r in allrows if sel(r)]
        for sp in ('train', 'test'):
            ss = [r for r in rr if r['split'] == sp]
            crowd = np.array([r['p'] for r in ss])
            rule = np.array([hn[r['checkpoint_id']][0] if r['checkpoint_id'] in hn else r['p'] for r in ss])
            sc = lambda p: {k: v for k, v in s1.scores(ss, p).items() if k != 'by_position'}
            out['whole_set_%s_%s' % (name, sp)] = {'crowd': sc(crowd), 'rule': sc(rule),
                                                   'rule_vs_crowd': s1.family_bootstrap(ss, rule, crowd),
                                                   'rows_with_hn': int(sum(r['checkpoint_id'] in hn for r in ss))}
    json.dump(out, open(os.path.join(HERE, 'score_round2.json'), 'w'), indent=1)
    def line(name, b):
        if not b:
            return
        print('%-14s n=%3d ev=%2d fam=%2d  crowd %.4f  hn %.4f  half %.4f  hn-crowd %+.4f [%+.4f,%+.4f] %.0f%%  half-crowd %+.4f [%+.4f,%+.4f]' % (
            name, b['crowd']['n_checkpoints'], b['crowd']['n_events'], b['crowd']['n_families'],
            b['crowd']['event_weighted'], b['hard_numbers']['event_weighted'], b['halfway']['event_weighted'],
            b['hn_vs_crowd']['diff'], *b['hn_vs_crowd']['ci95'], 100 * b['hn_vs_crowd']['share_a_better'],
            b['halfway_vs_crowd']['diff'], *b['halfway_vs_crowd']['ci95']))
    print('missing', len(missing), 'recognised', out['recognised_round2'], 'moved', out['moved_round2'])
    for grp in ('round2', 'pooled'):
        for sp in ('train', 'test', 'all'):
            line(grp + ' ' + sp, out[grp][sp])
    for k, v in out.items():
        if k.startswith('whole_set'):
            print(k, 'rows_hn', v['rows_with_hn'], {m: round(v[m]['event_weighted'], 5) for m in ('crowd', 'rule')},
                  {m: round(v[m]['nonpolitical'] or 0, 5) for m in ('crowd', 'rule')},
                  'fam', {m: round(v[m]['family_weighted'], 5) for m in ('crowd', 'rule')},
                  'diff', round(v['rule_vs_crowd']['diff'], 5), [round(x, 5) for x in v['rule_vs_crowd']['ci95']])


if __name__ == '__main__':
    main(sys.argv[1])
