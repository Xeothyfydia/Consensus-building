from reconcile import HERE, BASE, rows, stamp, save, Counter
from pathlib import Path
from functools import cache
import subprocess, sys, re, hashlib

@cache
def batch(path):
    return list(rows(BASE.parent/path))

def candidates():
    for r in rows(HERE/'reconciliation.jsonl'):
        if r['status']!='candidate':
            continue
        for ref,i in r['strict_candidates']:
            if 'hard_number_remainder/' in ref:
                path,line=ref.split(':')
                a=batch(path)[int(line)-1]
                yield int(path.split('batch')[-1].split('.')[0]),r,a,a['evidence'][i],ref,i

def url(e):
    return e['source_url'].replace('history.house.gov','historycms.house.gov')

def fetch(folder):
    from concurrent.futures import ThreadPoolExecutor
    folder.mkdir(exist_ok=True)
    def get(u):
        path=folder/hashlib.sha256(u.encode()).hexdigest()
        if not path.exists():
            proc=subprocess.run(['curl','-fsSL','--max-time','25','--retry','1',u],capture_output=True)
            if proc.returncode:
                print('unavailable',u,flush=True)
                return
            path.write_bytes(proc.stdout)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(get,sorted({url(x) for _,_,_,e,_,_ in candidates() for x in [e,*e.get('sources',[])]})))

from html import unescape

def clean(s):
    return re.sub(r'\s+', ' ', re.sub(r'\.{2,}', ' ',s)).strip()

@cache
def source(folder,u):
    p=folder/hashlib.sha256(u.encode()).hexdigest()
    if not p.exists():
        return None,''
    raw=p.read_bytes()
    if raw.startswith(b'%PDF'):
        s=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True)
    else:
        s=raw.decode(errors='replace')
        s=unescape(re.sub(r'<[^>]+>', ' ',re.sub(r'<(script|style)\b.*?</\1>', '',s,flags=re.I|re.S)))
    return hashlib.sha256(raw).hexdigest(),s

def nums(s):
    return {float(x) for x in re.findall(r'(?<!\d)\d+(?:\.\d+)?',re.sub(r'(?<=\d),(?=\d{3}\b)','',s))}

def house(n,e,s):
    v=e['value']
    lines=[clean(line) for line in s.splitlines()]
    if n==1:
        rep,dem,total,margin,party=v.values()
        assert abs(rep-dem)==margin
        assert party==('Democratic' if dem>rep else 'Republican')
        return [next(x for x in lines if all(f'{k:,}' in x for k in [rep,dem,total]) and x.split()[0] in e['text'])]
    if n==11:
        table=s.lower().split('recapitulation of votes cast in arizona')[-1]
        entries=[clean(x) for x in table.splitlines() if 'district' in x][:9]
        assert len(entries)==9
        dem=[]
        for i,x in enumerate(entries,1):
            assert x.startswith(str(i))
            a,b=[int(k.replace(',','')) for k in re.findall(r'\d+,\d{3}',x)[:2]]
            if b>a: dem.append(i)
        assert dem==v['democratic_won_districts']
        return entries
    if n==55:
        names=['Klobuchar','White','Whiting','Lacey','Write-in']
        a,b,c,d,f,total,m,x,y=v.values()
        assert sum([a,b,c,d,f])==total and m==a-b
        assert [round(100*k/total,4) for k in [a,b]]==[x,y]
        values=[a,b,c,d,f]
    else:
        vals=list(v.values())
        values=[x for x in vals if type(x)==int]
        if n!=47: assert abs(values[0]-values[1])==values.pop()
        names=[vals[vals.index(x)-1] for x in values]
        if n==10:names=[vals[1],vals[4]]
        if n==44:names[-1]='Write-in'
        if n==50:
            extras=next(x for x in vals if isinstance(x,dict))
            names.extend(extras)
            values.extend(extras.values())
    return [next(x for x in lines if name.lower() in x.lower() and x.endswith(f'{num:,}')) for name,num in zip(names,values)]

patterns={
 3:'24,532',12:'Benoît PAYAN .LUG. 4452',14:'Lasher.*?7,410|Northrup.*?4,839|14,081',
 16:'119th Congress ',23:'119th Congress ',18:'37 %',24:r'Net income .{0,4}(?:3,859|2,773)',
 25:'1.4 trillion',27:'Zelenskyy met his Russian',28:'Customs Duties 31,733',29:'1,800',30:'69 % of Ukrainians',
 32:'83,389',34:'2.25%',35:'President Trump dedicated',37:'no equity in OpenAI',40:'Veo 3.1',
 41:'30B parameter',42:'2.3 billion',51:'235,118|66,490|7,578|322,803|4,415|8,567',54:'19,215'
}
def extract(folder,n,e):
    docs=[dict(url=u,sha256=source(folder,u)[0]) for u in sorted(set(url(z) for z in [e,*e.get('sources',[])]))]
    h,s=source(folder,url(e))
    result=dict(batch=n,documents=docs,excerpts=[])
    if not h:
        result.update(check='unavailable')
    elif 'historycms' in url(e):
        result.update(check='clerk_table',excerpts=house(n,e,s))
    else:
        t=clean(s)
        pattern=patterns.get(n)
        if n==2:
            pattern=next(x for x in ['200 million','3.9 billion','2.8 billion','10.7 billion','1.4 trillion','80-19'] if x in e['text'].replace('–','-'))
        if 'wikipedia' in url(e):
            pattern=f"{next(k for k in e['value'].values() if type(k)==int):,}"
        if pattern:
            for match in re.finditer(pattern,t,re.I):
                result['excerpts'].append(t[max(0,match.start()-72):match.start()+164])
                if n not in [14,51] or len(result['excerpts'])>=6:break
        found=nums(t)
        result['not_literal']=[x for x in e['value'].values() if type(x) in [float,int] and x not in found]
        result['check']=('secondary_numeric' if 'wikipedia' in url(e) or n==27 or 'variety.com' in url(e) or 'voanews.com' in url(e)
                         else 'partial' if n in [35,37,40] or not result['excerpts'] else 'publisher_excerpt')
    return result

def relevance(n,q):
    if n==1:
        return 'statewide_presidential_proxy' if not re.search('primary|nominee',q,re.I) else 'weak_partisan_proxy_for_primary'
    if n in [3,13,17,18,28,29,41]:return 'weak_indirect'
    if n in [2,24,25,42]:return 'business_context'
    if n in [8,9,10,21,22,26,44]:return 'historical_district_check_boundaries'
    if n in [4,5,6,7,12,14,15,19,20,32,39,45,46,47,48,49,50,51,52,53,54,55]:return 'prior_candidate_result'
    if n in [11,16,23,33]:return 'institutional_baseline'
    if n in [40,43]:return 'derived_interval'
    return 'historical_context'

def audit(folder=None):
    summaries={} if folder else {x['claim']:x for x in rows(HERE/'prior_sources.jsonl')}
    train={r['checkpoint_id']:r for r in rows(HERE.parent/'train.jsonl.gz')}
    output=[]
    for n,r,a,e,ref,i in sorted(candidates(),key=lambda x:x[0]):
        k=r['checkpoint_id']
        assert k==a['checkpoint_id'] and train[k]['split']=='train'
        assert all(stamp(a[z])==stamp(r[z]) for z in ['as_of_utc','crowd_observed_at_utc'])
        assert train[k]['event_key']==r['event_key']==a['event_key']
        times=['published_at_utc','available_at_utc']
        latest=max(stamp(z[f]) for z in [e,*e.get('sources',[])] for f in times)
        gaps=[(stamp(r[f])-latest).total_seconds() for f in ['crowd_observed_at_utc','as_of_utc']]
        assert min(gaps)>0
        claim=hashlib.sha256((str(n)+url(e)+e['text']).encode()).hexdigest()[:16]
        if claim not in summaries:
            assert folder
            summaries[claim]=dict(claim=claim,**extract(folder,n,e))
        summary=summaries[claim]
        prompt=train[k]['messages'][-1]['content']
        anchors=[x for x in e['value'].values() if type(x) in [int,float]]
        if n==2: anchors=list(nums(e['text'])-{2022,2023,2024,2025,3,12}) or anchors
        overlaps=sorted(set(anchors)&nums(prompt))
        flags=[]
        if max(stamp(e[f]) for f in times)<latest:flags.append('aggregate_timestamp_too_early')
        if any('withheld' in str(x) for x in r['prior']):flags.append('preserve_prior_withhold')
        if n in [16,23]:flags.append('opening_date_is_not_page_publication')
        if n==35:flags.append('pre_meeting_appearance_insufficient')
        if n==43:flags.append('repo_creation_not_release')
        if n in [34,38]:flags.append('rate_or_price_already_visible')
        if n==49:flags.append('vote_pair_repeats_batch6')
        if n==2 and 'Powell' in e['text']: category='confirmation_precedent'
        else: category=relevance(n,r['question'])
        if overlaps: flags.append('check_prompt_overlap')
        if summary['check'] not in ['clerk_table','publisher_excerpt']:flags.append('needs_primary_review')
        prior=[z['batch'] for z in output if z['checkpoint_id']==k and z['key_numbers']==anchors]
        if prior:flags.append('same_numeric_vector')
        if n==24 or n==25:
            if any(z['checkpoint_id']==k and z['batch']==2 for z in output):flags.append('check_rounded_or_repeated_measure')
        output.append(dict(checkpoint_id=k,batch=n,ref=ref.split('/')[-1],index=i,claim=claim,
                           latest_recorded_utc=latest.isoformat(),seconds_before_quote=gaps[0],
                           seconds_before_checkpoint=gaps[1],check=summary['check'],relevance=category,
                           key_numbers=anchors,in_prompt=overlaps,flags=flags))
    assert len(output)==478 and len({x['checkpoint_id'] for x in output})==350
    if folder:save('prior_sources.jsonl',summaries.values())
    save('prior_checks.jsonl',output)
    for key in ('check','relevance','flags'):
        print(Counter(y for x in output for y in (x[key] if key=='flags' else [x[key]])))
    print(len(summaries),min(z['seconds_before_quote'] for z in output))
    for checks in [['clerk_table'],['clerk_table','publisher_excerpt']]:
        print(checks,len({z['checkpoint_id'] for z in output if z['check'] in checks}))

if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else None
    if folder and '--fetch' in sys.argv:fetch(folder)
    audit(folder)
