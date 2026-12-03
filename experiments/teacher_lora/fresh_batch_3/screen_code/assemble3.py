# Batch 3 assembly: the 16 partial-batch Polymarket rows first (fixed order), then the rest. Batch 2 final checks:
# drop settled at/before cutoff, title-overlap report vs used questions, 3-97% band applied last.
import json,sys,datetime as dt,collections
sys.path.insert(0,'.')
from famkey import toks
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
u=json.load(open('used3.json')); UT=[(t,toks(t)) for t in u['titles'] if t]; UF=set(u['families'])
part=json.load(open('partial_rows.json')); pk=[r['event_key'] for r in part]
pm=[r for r in json.load(open('p_snap3.json'))]; ks=json.load(open('k_snap3.json'))
for r in pm: r['source']='polymarket'
EXCL={'eli-lilly-quarterly-results-2026':'alias of a used Eli Lilly question'}
log=collections.Counter(); rows=[]; seen=set(r['family'] for r in part)
pmap={r['event_key']:r for r in pm}
fixed=[]
for r in part:
    x=pmap[r['event_key']]; x['review_flag']=r['review_flag']; fixed.append(x)
byf=collections.defaultdict(list)
for r in pm+ks:
    if r['event_key'] not in pk: byf[r['family']].append(r)
cand=[]
for f,rs in byf.items():
    if len(rs)>1: log['families_merged_across_sources']+=1
    cand.append(min(rs,key=lambda r:abs(r['crowd_probability']-.5)))
for r in cand:
    if r['family'] in EXCL: log['manual_alias_exclusion']+=1; continue
    if r['family'] in UF: log['family_name_already_used']+=1; continue
    if r['family'] in seen: log['family_already_in_batch_other_platform']+=1; continue
    if P(r['_settled'])<=P(r['forecast_as_of_utc']): log['settled_at_or_before_cutoff']+=1; continue
    if P(r['_settled'])<=P(r['planned_snapshot_utc']): log['settled_before_snapshot']+=1; continue
    seen.add(r['family']); rows.append(r)
pre=len(fixed)+len(rows)
inb=[r for r in rows if 0.03<=r['crowd_probability']<=0.97]
log['outside_3_97_band']=len(rows)-len(inb)
inb.sort(key=lambda r:(r['source'],r['family']))
final=fixed+inb
ov=[]
for r in final:
    tk=toks(r['market_question']); b=max(((len(tk&v)/max(1,len(tk|v)),t) for t,v in UT),default=(0,''))
    if b[0]>=0.4: ov.append((round(b[0],2),r['family'],r['market_question'],b[1]))
json.dump(final,open('final3.json','w'),indent=1)
json.dump(dict(log=log,pre_band=pre,final=len(final),overlap=ov),open('assemble3_log.json','w'),indent=1)
print(len(final),collections.Counter(r['source'] for r in final),collections.Counter(r['volume_floor'] for r in final),log)
for o in ov: print(o)
