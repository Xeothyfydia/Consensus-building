import json,collections,datetime as dt,sys,re
sys.path.insert(0,'.')
from famkey import toks
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00').replace(' ','T')+(':00' if s.endswith('+00') else ''))
rows=[]
for f,src in (('p_snap.json','polymarket'),('k_snap.json','kalshi_live'),('k_arch_snap.json','kalshi_archive')):
    for r in json.load(open(f)): r['_src']=src; rows.append(r)
by=collections.defaultdict(list)
for r in rows: by[r['family']].append(r)
used=json.load(open('used.json')); UF=set(used['families']); UT=[(t,toks(t)) for t in used['titles'] if t]
log=collections.Counter(); final=[]; overlap=[]
MANUAL={'tony-awards-2026':'alias of a used Tony nominations question','kamala-harris-2028-announcement-june-2026':'alias of a used Harris 2028 announcement question',
 'trump-presidency-exit-june-2026':'alias of used question "Trump out as President before GTA VI?"',
 **{f:'us-midterms-2026 alias (3 Nov US candidate race; Collin County Judge is in that family)' for f in ['tarrant-county-judge-election-2026','montgomery-county-judge-election-2026','harris-county-judge-election-2026','el-paso-county-judge-election-2026','williamson-county-judge-election-2026','bexar-county-judge-election-2026','fulton-county-commission-chair-election-2026','san-francisco-district-8-supervisor-election-2026','chicago-board-of-education-president-election-2026','providence-democratic-mayoral-primary-2026','richmond-mayoral-election-2026','st-petersburg-mayoral-election-2026']}}
manual_excluded=collections.Counter()
for fam,rs in sorted(by.items()):
    if fam in UF: log['family_name_already_used']+=1; continue
    if fam in MANUAL: manual_excluded[MANUAL[fam]]+=1; continue
    r=min(rs,key=lambda r:abs(r['crowd_probability']-.5))
    if len(rs)>1: log['families_merged_across_sources']+=1
    if P(r['_settled'])<=P(r['forecast_as_of_utc']): log['settled_at_or_before_cutoff']+=1; continue
    if P(r['_settled'])<=P(r['planned_snapshot_utc']): log['settled_before_snapshot']+=1; continue
    tk=toks(r['market_question'])
    best=max(((len(tk&u)/max(1,len(tk|u)),t) for t,u in UT),default=(0,''))
    if best[0]>=0.5: overlap.append((round(best[0],2),fam,r['market_question'],best[1]))
    final.append(r)
pre=len(final)
inband=[r for r in final if 0.03<=r['crowd_probability']<=0.97]
log['outside_3_97_band']=pre-len(inband)
json.dump(dict(manual_excluded=manual_excluded,log=log,pre_band=pre,in_band=len(inband),overlap=overlap),open('assemble_log.json','w'),indent=1)
json.dump(inband,open('final.json','w'),indent=1)
print(log,pre,len(inband)); print(*overlap,sep='\n')
