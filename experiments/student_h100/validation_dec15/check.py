"""Check transcribed aggregate contrasts. No individual predictions required."""
from pathlib import Path
import json
from math import isclose

def check(interval, gain):
    value, lo, hi = interval
    assert isclose(value, gain, abs_tol=1e-12) and -2 <= lo <= hi <= 2

for experiment in ['E40','E27','E19B']:
    report = json.loads(Path(__file__).with_name(experiment+'.json').read_text())
    special = dict(low=66,high=18,motivating=3,other_upper=15)
    if experiment=='E27':
        for group,n in special.items():
            assert report[group]['n']==report[group]['common']==n
        for arm in report['parsed']['natural']:
            for metric in ['jumps_50pp','mean_abs_pp']:
                def total(k):
                    return report[k][metric][arm]*(special[k] if metric=='mean_abs_pp' else 1)
                assert isclose(total('high'),total('motivating')+total('other_upper'))
    for group,g in report.items():
        if group=='parsed' or group in special:
            continue
        assert g['n']==dict(political=323,nonpolitical=176,extreme=141,without_brazil=334,exclude_indirect=493).get(group,499)
        if experiment=='E19B':
            assert g['complete_only']==g['crowd_fallback']
        for mode in ['checkpoint','family']:
            r=g.get('crowd_fallback',g)[mode]
            b=r['brier']
            assert all(0<=v<=1 for v in b.values())
            if experiment=='E40':
                delta={m:b[m+'_hidden']-b[m+'_visible'] for m in ('student','base')}
                for m,v in delta.items():
                    check(r['gain95'][m],v)
                    check(r['gain95'][m+'_vs_crowd'],b['crowd']-b[m+'_visible'])
                check(r['gain95']['student_minus_base'],delta['student']-delta['base'])
                a,c='student_hidden','student_visible'
            elif experiment=='E27':
                for reference in ['control','crowd']:
                    for arm,v in r['gain_vs_'+reference].items():
                        check(v,b[reference]-b[arm])
                a,c='control','combined'
            else:
                for ref,v in r['gain95'].items():
                    check(v,b[ref]-b['e19b'])
                a,c='precision_control','e19b'
            ci=r['gain_vs_control']['combined'] if experiment=='E27' else r['gain95']['student' if experiment=='E40' else 'precision_control']
            print(experiment,group,mode,g.get('paired',g.get('common',g.get('parsed'))),*(f'{x:.6f}' for x in [b[a],b[c],b['crowd'],*ci]))
