"""Checkpoint-specific alternative-source review after batch 55."""
import hashlib
import re
import subprocess
from reconcile import HERE, rows, stamp, save, Counter
from pathlib import Path
import sys

targets=[r for r in rows(HERE/'reconciliation.jsonl') if r['status']!='integrated'
         and not any('hard_number_remainder' in p[0] for p in r['strict_candidates'])]
assert len(targets)==218
prompts={r['checkpoint_id']:r['messages'][-1]['content'] for r in rows(HERE.parent/'train.jsonl.gz')}

def base(r):
    return {k:r[k] for k in ('checkpoint_id','event_key','question','as_of_utc','crowd_observed_at_utc')}

def check(r,e):
    assert max(stamp(e[k]) for k in ('published_at_utc','available_at_utc')) < min(stamp(r[k]) for k in ('as_of_utc','crowd_observed_at_utc'))

def house(pdf):
    digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
    assert digest=='9f747d0981f9c4b2d518960337fc31832ae90bf2d24cfa1a9f666ded162ff865'
    table=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True).split('Recapitulation of Votes Cast for United States Representatives, Election of November 5, 2024')[-1]
    states=dict(CA='California',FL='Florida',OH='Ohio',NC='North Carolina',VA='Virginia',TX='Texas')
    result=[]
    for r in targets:
        if 'House' not in r['question']:
            continue
        district=re.search(r'([A-Z]{2})-\d+',r['question'])
        name=states[district[1]] if district else 'Total'
        line=next(s.strip() for s in table.splitlines() if s.strip().startswith(name+' '))
        nums=re.findall(r'[\d,]+',line)
        rep,dem,total=nums[0],nums[1],nums[-1]
        assert all(n.replace(',','') not in prompts[r['checkpoint_id']].replace(',','') for n in (rep,dem,total))
        region=name+' statewide' if district else 'U.S. national'
        e=dict(kind='hard_number',series=region+' House votes by party',
               text=f'In the November 2024 House elections, {region} totals were {rep} Republican and {dem} Democratic votes out of {total} votes. These aggregates include different local contests and cannot establish district support or seat counts.',
               source_url='https://historycms.house.gov/Institution/Election-Statistics/2024election/',
               source_title='House Clerk, Statistics of the Presidential and Congressional Election of November 5, 2024, House recapitulation',
               source_quote=line,sha256=digest,published_at_utc='2025-03-11T03:59:59Z',available_at_utc='2025-03-19T15:53:10Z',
               observed='2024-11-05',units='votes',value=dict(zip(('Republican','Democratic','total'),[int(n.replace(',','')) for n in (rep,dem,total)])))
        check(r,e)
        result.append(dict(**base(r),status='direct_context_candidate',evidence=[e]))
    save('house_aggregate_batch56.jsonl',result)
    print(len(result),len(set(r['event_key'] for r in result)))
    return result

if __name__=='__main__':
    house(Path(sys.argv[1]))
