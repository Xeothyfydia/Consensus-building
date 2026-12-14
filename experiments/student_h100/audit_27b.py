"""CPU validation review. Rank excess loss, with no automatic rationale judgments."""
from collections import defaultdict
from datetime import date
from statistics import mean
import json
from paired_effects import DATA, HERE, OUT, load_rows, save, effects, bootstrap


def check_sensitivity(rows):
    ref = json.loads((HERE/'job785/summary.json').read_text())
    a,b = [effects(rows,m,ref[m])['quote_response'] for m in ('base','student')]
    fam = {r['checkpoint_id']:r['family'] for r in rows
           if r['domain']=='political' and r['evidence_class']!='timeline_only'}
    if len(fam)!=297 or not fam.keys() <= a.keys() & b.keys():
        raise ValueError('Unexpected political subset')
    return bootstrap({k:b[k]-a[k] for k in fam},fam)


def audit(rows, records):
    meta = {r['checkpoint_id']:r for r in rows}
    if len(meta)!=499 or len(records)!=499 or set(meta)!={x['id'] for x in records}:
        raise ValueError('Expected 499 matched IDs')
    deadlines = json.loads((HERE.parent/'multi_checkpoint_step2/deadlines.json').read_text())
    labels = json.loads((HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    groups = defaultdict(list)
    ranked = []
    for x in records:
        r = meta[x['id']]
        p,c,y = x['q27'],r['crowd_probability'],labels[r['event_key']]
        if c!=x['crowd'] or y!=x['y'] or p is None or not 0<=p<=1:
            raise ValueError(x['id'])
        deadline = deadlines.get(r['event_key'],{})
        horizon = 'unknown'
        if deadline.get('source') in ('question','polymarket_endDate') and deadline.get('deadline'):
            days = (date.fromisoformat(deadline['deadline'][:10])-date.fromisoformat(r['as_of_utc'][:10])).days
            if days>=0:
                horizon = '0-30d' if days<=30 else '31-90d' if days<=90 else '91+d'
        band = '<10%' if c<.1 else '10-<30%' if c<.3 else '30-<70%' if c<.7 else '70-<90%' if c<.9 else '90%+'
        loss = (p-y)**2-(c-y)**2
        for group in ('all','forced' if x['forced'] else 'natural',band,horizon,r['domain']):
            groups[group].append((loss,abs(p-c),r['family']))
        ranked.append(dict(id=x['id'],family=r['family'],crowd=c,q27=p,y=y,forced=x['forced'],
                           excess=loss,question=r['messages'][1]['content'].splitlines()[2],
                           answer=x['answer']))
    summaries = {g:dict(n=len(v),families=len({f for _,_,f in v}),
                        excess=mean(l for l,_,_ in v),move_pp=100*mean(m for _,m,_ in v))
                 for g,v in groups.items()}
    top = sorted(ranked,key=lambda r:-r['excess'])[:20]
    return dict(groups=summaries,top20=top)


if __name__=='__main__':
    rows = load_rows(DATA/'inputs.jsonl.gz','validation')
    report = audit(rows,json.loads((OUT/'validation-records.json').read_text()))
    if abs(report['groups']['all']['excess']-.016178049879759522)>1e-10:
        raise ValueError('27B aggregate differs from job 784')
    report['political_no_timeline_only'] = check_sensitivity(rows)
    save(OUT/'audit-27b-v1.json',report)
    print('Political response difference excluding timeline-only rows:',json.dumps(report['political_no_timeline_only']))
    print('27B minus crowd Brier. Positive = worse. Horizon uses scheduled dates only where available.')
    for name,g in sorted(report['groups'].items()):
        print(f"{name} n={g['n']} families={g['families']} excess={g['excess']:+.5f} move={g['move_pp']:.2f}pp")
    for i,x in enumerate(report['top20'],1):
        print(f"{i}. {x['id']} {x['question']} crowd={x['crowd']} 27B={x['q27']} y={x['y']} forced={x['forced']} excess={x['excess']:+.5f}")
    print('First five final answers')
    for i,x in enumerate(report['top20'][:5],1):
        print(i,x['answer'])
