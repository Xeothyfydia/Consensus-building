# Batch 3 Kalshi event-level filter (no market data needed): union of the batch 3 series sweep and batch 2's event pull,
# keep categories, noise and alias rules, used series / used families / batch 2 series exclusions. Writes the list of events still needing markets.
import json,re,collections,sys,os
sys.path.insert(0,'.')
from aliases import alias,NOISE2
from k_families import K,EXCLUDED_SERIES_REASON
from k_arch_families import A
used=json.load(open('used3.json')); UF=set(used['families']); US=set(json.load(open('used_series.json')))
KEEP={'Elections','Politics','Economics','Science and Technology','Companies','Entertainment','Health','AI','World','Transportation','Social'}
NOISE=re.compile(r'(today|tomorrow|this week|daily|per day|hourly|intraday|mention|say |says |tweet|post on X|Truth Social|YouTube|views|Spotify streams|box office opening|Rotten Tomatoes|temperature|gas price|diesel|price of|stock|S&P|Nasdaq|Dow|Bitcoin|ETH|vote percent|margin|combo|parlay|exact outcome|how many votes|seats will|seats in)',re.I)
SEX={s:r for r,ss in EXCLUDED_SERIES_REASON.items() for s in ss.split()}
B2={**A,**{k:v for k,v in K.items() if '-' not in k}}
ev={}
def take(x):
    e=x['event_ticker']; old=ev.get(e)
    if old is None or (not old.get('markets') and x.get('markets')): ev[e]=x
for fn in ('ksweep_events.jsonl','ksweep2_events.jsonl','ksweep3_events.jsonl','ksweep4_events.jsonl','ksweep5_events.jsonl'):
    if os.path.exists(fn):
        for l in open(fn): take(json.loads(l))
if '--with-b2' in sys.argv:
    for l in open('../fb2/kalshi_events.jsonl'):
        x=json.loads(l)
        if x.get('category') in KEEP: take(x)
R=collections.Counter(); keep=[]
for e,x in ev.items():
    s=x['series_ticker']; t=x['title']+' '+x.get('sub_title','')
    if x.get('category') not in KEEP: R['category']+=1; continue
    if NOISE.search(t) or NOISE2.search(t): R['noise_title']+=1; continue
    if s in US: R['series_has_used_event_key']+=1; continue
    if s in SEX: R['batch2_series_exclusion']+=1; continue
    if B2.get(s) in UF: R['batch2_family_now_used']+=1; continue
    a=alias(t)
    if a: R['alias']+=1; continue
    keep.append(dict(event_ticker=e,series=s,category=x['category'],title=x['title'],sub=x.get('sub_title',''),has_markets=bool(x.get('markets')),b2fam=B2.get(s)))
json.dump(keep,open('k3_event_pool.json','w')); json.dump(R,open('k3_event_reasons.json','w'))
print(len(ev),len(keep),sum(not k['has_markets'] for k in keep),R.most_common())
