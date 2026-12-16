import json,hashlib,re,datetime as dt
from pathlib import Path
from getdata import data
from fetch import days,base,fetch
R=Path('../../..')
D=R/'training_data/multi_checkpoint_v1/test_extension'
s=json.load(open('KXHMONTH-26OCT.candidate'))
family='noaa-global-monthly-temperature-record'
code=s['event_key']
ts=dt.datetime.fromisoformat
ev=[]
for d in days:
 fetch(d)
 p=Path(d+'.nc')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==json.load(open('sources.json'))[d]
 issued,g,t=data(str(p))
 issued=ts(issued)
 name='ct5km_ssta_v3.1_'+p.name
 mod=re.search(re.escape(name)+r'</a></td><td class="indexcollastmod">([\d: -]+)',Path('listing.html').read_text())[1].strip()
 pub=max(issued.date(),ts(mod).date())
 observed=dt.date.fromisoformat(d)
 avail=(pub+dt.timedelta(days=1)).isoformat()+'T12:00:00+00:00'
 print(d,issued,mod,g,t,avail)
 ev.append(dict(entry_id='crw-'+d,source_url=base+name,publication_date=pub.isoformat(),available_by_utc=avail,observed=observed.isoformat(),raw_source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),issued_utc=issued.isoformat(),archive_last_modified=mod,text=f'For {observed}, NOAA Coral Reef Watch daily sea-surface temperature anomalies averaged {g:+.3f} °C across valid ocean cells globally and {t:+.2f} °C in the Niño 3.4 region (area-weighted calculations). These are ocean indicators with their own climatology, distinct from the monthly NOAA land-and-ocean index.'))
def rows(name,x):
 Path(name).write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in x))
cp=[]
s['question']='Will October 2026 be the hottest October ever globally?'
s['rules_primary']+=' NOAA ranks Octobers by the global land-and-ocean temperature anomaly.'
import gzip
quotes={q['t']:q for q in json.load(gzip.open('candles/KXHMONTH-26OCT.json.gz'))['points']}
for p in s['checkpoints']:
 if p['as_of_utc']>='2026-11':continue
 q=ts(p['crowd_observed_at_utc'])
 a=ts(p['as_of_utc'])
 quote=quotes[int(q.timestamp())]
 assert 0<(a-q).total_seconds()<=7*86400 and quote['spread']<=.1
 assert (quote['bid'],quote['ask'],quote['p'])==(p['yes_bid'],p['yes_ask'],p['crowd_probability'])
 fresh=[e for e in ev if ts(e['available_by_utc'])<q and ts(e['available_by_utc'])+dt.timedelta(hours=24)<=a]
 ids=[e['entry_id'] for e in fresh]
 assert len(ids)>=5 and (not cp or len(ids)>=len(cp[-1]['visible_entry_ids'])+2)
 prompt='Question: '+s['question']+'\n\nResolution criteria: '+s['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{e['publication_date']}: {e['text']}" for e in fresh)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']:.3f}."
 cp.append(dict(checkpoint_id=code+'@'+p['as_of_utc'][:10].replace('-',''),event_key=code,parent_event=s['parent_event'],split='test_extension',family=family,position=len(cp)+1,**p,visible_entry_ids=ids,input=prompt))
assert len(cp)==4
for q in cp:q['of']=len(cp)
seen=[]
for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{n}.jsonl' for n in ['train','validation','test']),*sorted(D.glob('batch*_events.jsonl')),D/'remaining_screened_queue.jsonl']:
 for l in p.open():
  r=json.loads(l);q=r.get('input',r.get('question',''));q=q.splitlines()[0] if isinstance(q,str) and q else str(q)
  assert not re.search('KXHMONTH|KXGTEMP|hottest|warmest|global temp|global (land|surface)',q+' '+str(r.get('family',''))+' '+str(r.get('event_key',''))+' '+str(r.get('parent_event','')),re.I),q
 seen.append(str(p.relative_to(R)))
e={k:s[k] for k in ['event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history']}
ref=json.loads((D/'batch1_events.jsonl').read_text());e.update(family=family,disjointness_checked_against=seen,eligible_sibling_contracts=[code],selection_rule=ref['selection_rule'],quote_method=ref['quote_method'],discarded_checkpoint_reason='Exclude November checkpoint after the October observation window and contractual last trading day.',contract_terms_url='https://assets.kalshi.com/contract_terms/HMONTH.pdf')
rows('events.jsonl',[e]);rows('checkpoints.jsonl',cp);rows('timeline.jsonl',ev)
