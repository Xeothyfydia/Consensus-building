from pathlib import Path
import gzip,hashlib,re,json,datetime as dt,calendar
D=Path(__file__).resolve().parent
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in D.glob('KXLAY*.json')]
sel,=candidates
code=sel['event_key'];parent=sel['parent_event'];family='us-information-sector-layoffs-2026'
assert '447,000' in sel['rules_primary']
ts=dt.datetime.fromisoformat
events=[]
for i,d in enumerate('0313 0331 0505 0602 0630 0804 0901 0929'.split(),1):
    raw=gzip.open(D/(d+'.html.gz')).read()
    page=raw.decode('latin1')
    day=dt.datetime.strptime('2026'+d,'%Y%m%d').date()
    assert 'For release 10:00 a.m. (ET) '+day.strftime('%A, %B %-d, %Y') in page
    assert 'Last Modified Date:</strong> '+day.strftime('%B %d, %Y') in page
    for table,col,kind in [(12,4,'unadjusted'),(5,6,'seasonally adjusted')]:
        name='jolts_table'+str(table)
        assert 'Table '+str(table)+'. Layoffs and discharges' in page
        assert f'id="{name}.h.2.{col}">'+calendar.month_abbr[i] in page
        row=page.split('id="'+name+'.r.2.1.5"')[1].split('</tr>')[0]
        assert '>Information<' in row
        numbers=re.findall('datavalue">([0-9.]+)',row)
        last,now=map(int,numbers[col-3:col-1])
        text=f'BLS JOLTS Table {table}, Information sector layoffs and discharges ({kind}): provisional {calendar.month_name[i]} 2026 level {now:,},000.'
        if i>1:text+=f' The same release reports {last:,},000 for {calendar.month_name[i-1]}, superseding the provisional figure.'
        events.append(dict(entry_id=f'info26-{i}-{table}',source_url=f'https://www.bls.gov/news.release/archives/jolts_{d}2026.htm',publication_date=day.isoformat(),available_by_utc=day.isoformat()+'T14:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(information sector.*layoff|layoff.*information sector|tech layoffs in 2026)',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('layoff_events.jsonl',[z]);rows('layoff_timeline.jsonl',events);rows('layoff_checkpoints.jsonl',check)
