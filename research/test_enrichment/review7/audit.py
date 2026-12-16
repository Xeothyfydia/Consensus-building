"""Local candidate and question review. Only event identifiers and questions from other splits."""
import json, re
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
if not __debug__:
    raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parents[1]
training=root.parents[1]/'training_data'
multi=training/'multi_checkpoint_v1'
prior=multi/'test_extension'
simple=training/'simple_forecasting_v1/verification'
reviewed=[root/name for name in (
    'additional/batch6_events.jsonl',
    'adp5/adp_events.jsonl',
    'brazil6/brazil_events.jsonl',
    'climate/events.jsonl',
    'energy4/spain_events.jsonl',
    'federal5/fed_events.jsonl',
    'gdp5/sa_events.jsonl',
    'labor4/france_events.jsonl',
    'labor5/japan_events.jsonl',
    'labor6/mexico_events.jsonl',
    'layoffs4/layoff_events.jsonl',
    'new_events/batch4_events.jsonl',
    'new_events/batch5_events.jsonl',
    'policy6/vote_events.jsonl',
)]

# Scoped copy of the original audit_extensions.py checks.
def structural(root,reviewed):
    """Offline structural checks. Do not consume outcomes."""
    import json,math,gzip
    from pathlib import Path
    from datetime import datetime,timedelta

    def read(path):
        return list(map(json.loads,path.read_text().splitlines()))
    def stamp(v):
        x=datetime.fromisoformat(v)
        assert x.utcoffset() is not None
        return x
    old=root.parents[1]/'training_data/multi_checkpoint_v1/test_extension'
    prior=[row for path in [*old.glob('batch*_events.jsonl'),old/'remaining_screened_queue.jsonl'] for row in read(path)]
    parents={r['parent_event'] for r in prior}
    assert len(parents)==17
    families={r['family'] for r in read(root/'inventory.jsonl')+prior if 'family' in r}
    for f in reviewed:
        event,=read(f)
        assert event['parent_event'] not in parents and event['family'] not in families
        parents.add(event['parent_event'])
        families.add(event['family'])
        rows=read(f.with_name(f.name.replace('events','checkpoints')))
        timeline=read(f.with_name(f.name.replace('events','timeline')))
        assert len(rows)>=3 and len({r['entry_id'] for r in timeline})==len(timeline)
        candles=json.load(gzip.open(f.parent/"candles"/(event["event_key"].split(":")[1]+".json.gz")))
        assert candles["canonical_json_sha256"]==event["price_history"]["canonical_json_sha256"]
        quotes={p["t"]:p for p in candles["points"]}
        last=None
        prev=set()
        for r in rows:
            assert r['event_key']==event['event_key'] and r['family']==event['family']
            assert r['checkpoint_id']==event['event_key']+'@'+r['as_of_utc'][:10].replace('-','')
            a,q=map(stamp,[r['as_of_utc'],r['crowd_observed_at_utc']])
            assert stamp(event['market_open_utc'])<=q<a<stamp(event['close_utc'])
            assert a-q<=timedelta(days=7) and (last is None or a-last>=timedelta(days=7))
            b,h=r['yes_bid'],r['yes_ask']
            point=quotes[q.timestamp()]
            assert (b,h,r["crowd_probability"])==(point["bid"],point["ask"],point["p"])
            assert 0<=b<=h<=1 and h-b<=.10000001 and math.isclose(r['crowd_probability'],(b+h)/2,abs_tol=1e-10)
            visible=set(r['visible_entry_ids'])
            assert visible>prev and len(visible)>=5
            assert visible<={t['entry_id'] for t in timeline}
            for t in timeline:
                if t['entry_id'] in visible:
                    v=stamp(t['available_by_utc'])
                    assert v<q and v+timedelta(days=1)<=a
                    assert t['text'] in r['input']
                else:
                    assert t['text'] not in r['input']
            last,prev=a,visible

structural(root,reviewed)

def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]

def normal(text):
    return ' '.join(text.lower().split())

def question(x):
    return x.splitlines()[0].removeprefix('Question: ') if isinstance(x,str) else x['question']

comparison=set()
for name,path in [(n,simple/(n+'.jsonl')) for n in ('train','validation','test')]+[(n,multi/n/'checkpoints.jsonl') for n in ('full','pilot')]:
    for r in read(path):
        comparison.add((name,r['event_key'],r['family'],question(r['input'])))
for path in [*prior.glob('batch*_events.jsonl'), prior/'remaining_screened_queue.jsonl', root/'inventory.jsonl']:
    for r in read(path):
        comparison.add((path.name,r.get('event_key','')+' '+r.get('parent_event',''),r.get('family',''),r.get('question','')))

patterns={
 'KXADP':('ADP',), 'KXHMONTH':('hottest|warmest|temperature record',),
 'KXESGDPQOQF':('spain|spanish','gdp|gross domestic product'),
 'KXSAGDPQOQ':('south africa','gdp|gross domestic product'),
 'KXFEDEMPLOYEES':('federal|government','staff|workforce|employee|payroll'),
 'KXLAYOFFSYINFO':('layoffs|discharges',), 'KXMORTGAGERATE':('mortgage|30.yr frm',),
 'KXFOMCDISSENTCOUNT':('dissent',)}
countries={'CAN':'canad','BR':'brazil','FRA':'france|french','JPN':'japan','MEX':'mexic','UK':r'\buk\b|britain|british|united kingdom'}
related={'KXADP':r'KXPAYROLLS-26JUL','KXFEDEMPLOYEES':'KXPAYROLLS|KXJOLTSOPEN','KXLAYOFFSYINFO':'KXJOLTSOPEN','KXFOMCDISSENTCOUNT':r'fed rate|fomc|federal reserve'}
reports=[]
evidence=defaultdict(set)
for path in reviewed:
    event,=read(path)
    key=event['event_key']
    ticker=key.split(':')[1]
    parent=event['parent_event']
    series=parent.split('-')[0]
    family=event['family']
    snap=json.loads((path.parent/(ticker+('.candidate' if series=='KXHMONTH' else '.json'))).read_text())
    for field in ('parent_event','event_key','market_open_utc','close_utc'):
        assert snap[field]==event[field]
    rule=normal(event['rules_primary'])
    old=normal(snap['rules_primary'])
    assert rule==old or series=='KXHMONTH' and rule.startswith(old+' ')
    checkpoints=read(path.with_name(path.name.replace('events','checkpoints')))
    timeline=read(path.with_name(path.name.replace('events','timeline')))
    for item in timeline:
        for field in ('source_url','release_url','raw_source_sha256','text'):
            if item.get(field):
                evidence[item[field]].add(key)
    for row in checkpoints:
        assert row['input'].startswith('Question: '+event['question']+'\n\nResolution criteria: '+event['rules_primary']+'\n')
        a=datetime.fromisoformat(row['as_of_utc'])
        q=datetime.fromisoformat(row['crowd_observed_at_utc'])
        assert a<datetime.fromisoformat(event['decisive_bound_utc'])
        allowed={t['entry_id'] for t in timeline if datetime.fromisoformat(t['available_by_utc'])<q and datetime.fromisoformat(t['available_by_utc'])+timedelta(days=1)<=a}
        assert set(row['visible_entry_ids'])==allowed
    terms=patterns[series] if series!='KXUE' else (next(v for k,v in countries.items() if parent.startswith('KXUE-'+k)),r'unemploy|jobless|labour force survey')
    hits=[]
    neighbours=set()
    for name,other,fam,title in comparison:
        assert parent not in other and family!=fam and normal(event['question'])!=normal(title)
        if all(re.search(t,title,re.I) for t in terms):
            hits.append([name,other,title])
        if series in related and re.search(related[series],other+' '+title,re.I):
            neighbours.add((name,title))
    reports.append(dict(event_key=key,parent=parent,family=family,question=event['question'],original_question=snap['question'],rule=event['rules_primary'],original_rule=snap['rules_primary'],checkpoints=len(checkpoints),entries=len(timeline),distinct_source_urls=len({t['source_url'] for t in timeline}),terms=terms,question_hits=sorted(hits),related_examples=sorted(neighbours)[:3]))
assert len(set(normal(r['question']) for r in reports))==len(reports)
for r in reports:
    r['shared_evidence_with']=sorted({k for keys in evidence.values() if r['event_key'] in keys for k in keys if k!=r['event_key']})
    print(json.dumps(r,ensure_ascii=False))
