"""Rerun step 1 with time left measured to the scheduled deadline (deadlines.json)
instead of the decisive-event bound, plus the leak check."""
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'multi_checkpoint_step1'))
import run_step1 as s1  # noqa: E402


def load_rows_scheduled():
    deadlines = json.load(open(os.path.join(HERE, 'deadlines.json'), encoding='utf-8'))
    raw = {json.loads(l)['checkpoint_id']: json.loads(l) for l in open(s1.CHECKPOINTS, encoding='utf-8')}
    rows = s1.load_rows()
    for r in rows:
        as_of = s1.utc(raw[r['checkpoint_id']]['as_of_utc'])
        end = dt.datetime.fromisoformat(deadlines[r['event']]['deadline'] + 'T00:00:00+00:00')
        r['log_days_left'] = math.log1p(max((end - as_of).total_seconds() / 86400, 0))
    return rows


if __name__ == '__main__':
    rows = load_rows_scheduled()
    res = {}
    for name, sub in (('usable', [r for r in rows if r['usable']]), ('all', rows)):
        res[name], _ = s1.run(sub, name)
    json.dump(res, open(os.path.join(HERE, 'horizon_fix_results.json'), 'w'), indent=1)
    for k, r in res.items():
        print('==', k, r['chosen_lambda'])
        for part in ('cv', 'test'):
            for m in ('crowd', 'platt', 'horizon_platt', 'path_no_horizon', 'path_full', 'base_rate_only', 'horizon_only_leak_check'):
                if m not in r[part]:
                    continue
                s = r[part][m]
                print('  %-4s %-24s ovr %.5f pol %.5f nonpol %s ev %.5f fam %.5f' % (
                    part, m, s['overall'], s['political'], '%.5f' % s['nonpolitical'] if s['nonpolitical'] is not None else '-',
                    s['event_weighted'], s['family_weighted']))
        for m, b in r['bootstrap'].items():
            print('  ', m, {kk: (round(v['diff'], 4), [round(x, 4) for x in v['ci95']], v['share_a_better']) for kk, v in b.items()})
