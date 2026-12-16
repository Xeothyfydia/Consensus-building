import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXFOMCDISSENTCOUNT*.json'))]
assert len(candidates)==4
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='us-fomc-dissent-count-2026-june'
assert code.endswith('JUN-0')
ts=dt.datetime.fromisoformat
events=[]
sel['question']='Will there be zero dissenting votes at the June 17, 2026 FOMC meeting?'
urls=dict(line.split() for line in Path('sources.txt').read_text().splitlines())
for k,date,terms,text in [
 ('fed20251029','2025-10-29',['Voting against','Schmid','Miran'],'Two FOMC members dissented in October. Stephen Miran preferred a half-point cut and Jeffrey Schmid wanted rates unchanged.'),
 ('fed20251210','2025-12-10',['Voting against','Goolsbee','Schmid','Miran'],'Three members dissented in December. Miran wanted a half-point cut, while Austan Goolsbee and Schmid preferred no change.'),
 ('fed20260128','2026-01-28',['Voting against','Miran and Christopher J. Waller'],'Two members dissented in January. Miran and Christopher Waller both preferred a quarter-point cut.'),
 ('fed20260318','2026-03-18',['Voting against this action was Stephen I. Miran'],'Miran cast the only dissent in March, preferring a quarter-point cut.'),
 ('fed20260429','2026-04-29',['Voting against','Hammack','Kashkari','Logan','easing bias'],'Four members dissented in April. Miran preferred a quarter-point cut. Beth Hammack, Neel Kashkari and Lorie Logan backed unchanged rates but opposed the statement’s easing bias.'),
 ('jobs1','2026-05-08',['115,000','4.3 percent'],'The Bureau of Labor Statistics initially reported 115,000 additional nonfarm jobs in April and an unchanged unemployment rate of 4.3%.'),
 ('cpi','2026-05-12',['0.6 percent','3.8 percent'],'The Bureau of Labor Statistics reported that April CPI-U rose 0.6% on a seasonally adjusted monthly basis and 3.8% over 12 months.'),
 ('minutes','2026-05-20',['many participants indicated','easing bias','majority of participants highlighted'],'The April FOMC minutes said many participants would have preferred to remove language suggesting an easing bias. A majority saw some tightening as likely appropriate if inflation persisted above 2%. Participants include nonvoters.'),
 ('pce','2026-05-28',['0.4 percent','0.2 percent'],'The Bureau of Economic Analysis reported that April’s PCE price index rose 0.4% from March, or 0.2% excluding food and energy.'),
 ('jobs2','2026-06-05',['172,000','4.3 percent'],'The Bureau of Labor Statistics initially reported 172,000 additional nonfarm jobs in May and an unchanged unemployment rate of 4.3%.')]:
 raw=gzip.open(k+'.gz').read()
 day=dt.date.fromisoformat(date)
 page=' '.join(re.sub('<[^>]*>',' ',raw.decode()).split())
 assert day.strftime('%B %-d, %Y') in page and all(v in page for v in terms),k
 events.append(dict(entry_id=f'fomcvote26-{len(events)+1:02}',source_url=urls[k],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T08:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=text))
check=[]
for n,p in enumerate(sel['checkpoints'],1):
 available=[x for x in events if ts(x['available_by_utc'])<ts(p['crowd_observed_at_utc']) and ts(x['available_by_utc'])+dt.timedelta(hours=24)<=ts(p['as_of_utc'])]
 ids=[x['entry_id'] for x in available];assert len(ids)>=5;assert not check or set(ids)>set(check[-1]['visible_entry_ids'])
 t=p['as_of_utc'][:10].replace('-',''); cid=code+'@'+t
 prompt='Question: '+sel['question']+'\n\nResolution criteria: '+sel['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{x['publication_date']}: {x['text']}" for x in available)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']}."
 check.append(dict(checkpoint_id=cid,event_key=code,parent_event=parent,split='test_extension',family=family,position=n,of=len(sel['checkpoints']),**p,visible_entry_ids=ids,input=prompt))
assert len(check)>=3
z={k:sel[k] for k in ('event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history')}
z['family']=family;z['eligible_sibling_contracts']=[r['event_key'] for r in sorted(candidates,key=lambda x:x['event_key'])]
z['selection_rule']='Screen one parent, then choose the qualifying contract whose middle checkpoint midpoint is closest to 0.5 (upper middle for an even count); break ties by venue market ID.'
z['quote_method']='Daily native YES bid/ask closes; midpoint, maximum spread 0.10 and maximum candle age seven days. Timestamp is the interval end, not the time of an individual trade.'
existing=set()
for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{s}.jsonl' for s in ('train','test','validation'))]:
 for l in p.open():
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'dissent.*(Fed|FOMC)|(Fed|FOMC).*dissent',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('vote_events.jsonl',[z]);rows('vote_timeline.jsonl',events);rows('vote_checkpoints.jsonl',check)
