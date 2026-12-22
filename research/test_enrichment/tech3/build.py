import json
from datetime import datetime as D,timedelta as T
inventory=list(map(json.loads,open('../inventory.jsonl')))
facts=[]
def add(f,d,s,v,u,url,proof,ts=None):
    pub=D.fromisoformat(ts) if ts else D.fromisoformat(d+'T08:00:00+00:00')+T(days=1)
    keys={r['event_key'] for r in inventory if r['family'].startswith(f) and pub<D.fromisoformat(r['crowd_observed_at_utc']) and pub+T(days=1)<=D.fromisoformat(r['as_of_utc'])}
    for k in sorted(keys):facts.append(dict(event_key=k,series=s,value=v,unit=u,period=d,published_by=pub.isoformat().replace('+00:00','Z'),url=url,proof=proof))
for d,v,model in [
('2025-11-18',3,'Pro Preview'),('2025-12-17',3,'Flash Preview'),('2026-02-19',3.1,'Pro Preview'),('2026-02-26',3.1,'Flash Image Preview'),('2026-03-03',3.1,'Flash-Lite Preview'),('2026-03-26',3.1,'Flash Live Preview'),('2026-04-15',3.1,'Flash TTS Preview'),('2026-05-07',3.1,'Flash-Lite GA'),('2026-05-19',3.5,'Flash GA'),('2026-07-21',3.6,'Flash GA'),('2026-08-13',3.7,'Flash GA'),('2026-08-26',3.5,'Transcribe GA'),('2026-09-02',3.8,'Flash GA'),('2026-09-15',3.8,'Live GA'),('2026-09-22',3.8,'Flash TTS GA')]:
    url='https://ai.google.dev/gemini-api/docs/changelog#'+D.fromisoformat(d).strftime('%m-%d-%Y')
    family=model.replace(' Preview','').replace(' GA','').replace('Flash Live','Live')
    add('gemini',d,'Gemini API '+family+' version at public release (including previews)',v,'version',url,f'Google Gemini API changelog entry {d} announces Gemini {v} {model}.')
a='https://www.anthropic.com/news/'
for d,v,slug,b in [('2025-09-02',5,'anthropic-raises-series-f-at-usd183b-post-money-valuation','over $5B by August 2025'),('2026-02-12',14,'anthropic-raises-30-billion-series-g-funding-380-billion-post-money-valuation','$14B'),('2026-04-06',30,'google-broadcom-partnership-compute','over $30B')]:
    add('anthropic-s1',d,'Anthropic reported revenue run rate (lower bound)',v,'billion USD per year',a+slug,f'Anthropic reported run-rate revenue of {b}.')
    if v==14:add('anthropic-s1',d,'Anthropic Series G post-money valuation',380,'billion USD',a+slug,'Anthropic announced a $30B Series G at a $380B post-money valuation.')
add('anthropic-pentagon','2026-03-05','Contract exceptions sought by Anthropic',2,'exceptions',a+'where-stand-department-war','Anthropic described two narrow exceptions in discussions with the Department of War.')
o='https://openai.com/index/'
for f in ['openai-valuation','openai-federal']:
    for d,v,slug,info in [('2026-02-27',110,'scaling-ai-for-everyone','announced $110B investment at $730B pre-money'),('2026-03-31',122,'accelerating-the-next-phase-ai','closed $122B in committed capital at $852B post-money')]:
        add(f,d,'OpenAI funding round size reported to date',v,'billion USD',o+slug+'/',f'OpenAI {info}. Amounts overlap and are not additive.')
    if f=='openai-valuation':
        add(f,d,'OpenAI post-money valuation',852,'billion USD',o+slug+'/','March funding close announced a post-money valuation of $852B.')
    else:
        add(f,d,'OpenAI revolving credit facility (approximate)',4.7,'billion USD',o+slug+'/','OpenAI reported expanding the facility to approximately $4.7B.')
for url,(d,ts,v) in zip(open('spaceflight.txt').read().splitlines(),[('2026-01-29','2026-02-01T21:05:02Z',195),('2026-02-25','2026-02-27T17:32:32Z',512),('2026-05-22','2026-05-27T19:14:03Z',12),('2026-07-24','2026-08-04T16:06:10Z',13),('2026-09-28','2026-10-01T20:49:29Z',14)]):
    if v>100:add('spacex-ipo',d,'SpaceX Starlink satellites launched year to date',v,'satellites',url,f'Spaceflight Now reports {v} Starlink satellites launched in 2026 to date. Uses article dateModified.',ts)
    else:add('spacex-starship',d,'Starship test flight number launched',v,'flight number',url,f'Spaceflight Now reports Starship flight {v} launched. Uses article dateModified.',ts)
add('apple','2026-08-26','US adults uninterested in an Apple foldable device',75,'percent','https://www.macrumors.com/2026/08/26/most-arent-interested-in-a-foldable-iphone/','MacRumors reports CNET/YouGov online poll of 2,605 US adults, August 13–17, 2026. Demand context only.')
with open('facts.jsonl','w') as out:
    for x in facts:print(json.dumps(x),file=out)
print(len(facts),len(set(x['event_key'] for x in facts)))
