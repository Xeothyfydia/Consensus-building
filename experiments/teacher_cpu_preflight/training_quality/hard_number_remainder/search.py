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


def context():
    result=[]
    for r in targets:
        if 'Suez Canal' in r['question']:
            e=dict(kind='hard_number',series='2023 Suez Canal traffic mix',
                   text='UNCTAD reported around 26,000 Suez crossings in 2023, with container ships accounting for 23% of traffic by vessel count. This full-year historical mix predates much of the shipping disruption.',
                   source_url='https://unctad.org/system/files/official-document/osginf2024d2_en.pdf',
                   source_title='UNCTAD, Navigating troubled waters, p. 5',
                   source_quote='In 2023, around 26,000 vessels crossed the Suez Canal. Bulk carriers accounted for 28 per cent of the total traffic, followed by oil tankers (24 per cent) and container ships (23 per cent per cent).',
                   sha256='d7211c85a5905b7209cad1a99dbbe80727c8f37a614aa8db2960f2ba84cc2ab2',
                   published_at_utc='2024-02-23T12:00:00Z',available_at_utc='2024-02-23T12:00:00Z',
                   observed='2023',value=dict(approximate_vessels=26000,container_percent=23))
            assert not re.search(r'26,?000|23 ?%|23 per cent',prompts[r['checkpoint_id']])
        elif 'Anthropic' in r['question']:
            e=dict(kind='hard_number',series='Anthropic-reported GDPval-AA comparison',
                   text='Anthropic reported an approximately 144 Elo point advantage for Opus 4.6 over GPT-5.2 on GDPval-AA in February 2026. This measures knowledge work on a separate benchmark and gives no Arena rank.',
                   source_url='https://www.anthropic.com/news/claude-opus-4-6',
                   source_title='Anthropic, Introducing Claude Opus 4.6',
                   source_quote='Opus 4.6 outperforms the industry’s next-best model (OpenAI’s GPT-5.2) by around 144 Elo points',
                   published_at_utc='2026-02-06T12:00:00Z',available_at_utc='2026-02-06T12:00:00Z',
                   observed='2026-02-05',value=dict(approximate_elo_lead=144))
            assert '144' not in prompts[r['checkpoint_id']]
        else:
            continue
        check(r,e)
        result.append(dict(**base(r),status='direct_context_candidate',evidence=[e]))
    assert len(result)==13
    save('publisher_context_batch57.jsonl',result)
    return result

if __name__=='__main__':
    context()


def derive(r,eligible):
    k=r['checkpoint_id']
    for t in reversed(eligible):
        s=t['text']
        if s not in prompts[k]:
            continue
        if 'Netanyahu' in r['question'] and 'Netanyahu submitted a formal presidential pardon request' in s and t['public_at_utc'].startswith('2025-11-30'):
            return dict(feature='calendar_days_since_request',source=t,formula='UTC quote date minus 2025-11-30',
                        value=(stamp(r['crowd_observed_at_utc']).date()-stamp(t['public_at_utc']).date()).days)
        if not s.startswith('Republican primary > Polling: Poll source:'):
            continue
        for candidate,rival in [('AdamSteen','RandyFeenstra'),('DerekDooley','MikeCollins'),('RobertCharles','JonathanBush'),('BobbyCharles','JonathanBush')]:
            if candidate[-5:] not in r['question'] or 'Undecided:' not in s:
                continue
            pairs=dict(re.findall(r'(\w+): (\d+)%',s))
            if candidate in pairs and rival in pairs:
                return dict(feature='poll_margin_pp',source=t,formula=f'{candidate} percent minus {rival} percent',
                            value=int(pairs[candidate])-int(pairs[rival]))
    for name,date in [('Patel','2025-02-20'),('Hegseth','2025-01-24')]:
        if name in r['question']:
            ref,i=r['strict_candidates'][0]
            path,line=ref.split(':')
            e=list(rows(HERE.parents[2]/path))[int(line)-1]['evidence'][i]
            check(r,e)
            assert e['observed']==date
            return dict(feature='calendar_days_since_confirmation',source=e,formula='UTC quote date minus '+date,
                        value=(stamp(r['crowd_observed_at_utc']).date()-stamp(date+'T00:00:00Z').date()).days)


def archive(path):
    queries={
        'Park Sung':'detention|jail|arrest|warrant','Buckley':'actress|nomination|award',
        'Fedez':'Masini|Fedez|odds','Rocha':'extradit|transfer|custody',
        'anti-cartel':'cartel|intervention|incursion','Kostyantynivka':'Kost[yi]antynivka|Kostiantynivka',
        'Putin':'visit|summit|meeting','peace talks':'talks|negotiat|meeting','mobilization':'mobilis|mobiliz',
        'Sofiivka':'Sofiivka|Sofiyivka','ceasefire':'ceasefire|truce|meeting',
        'Patel':'resign|dismiss|remov|departure','Bolojan':'confidence|vote|resign',
        'Hegseth':'resign|dismiss|remov|departure','Netanyahu':'pardon|clemency',
        'Mexico GDP':'growth|GDP','attack Cuba':'attack|intervention|incursion',
        'Steen':'Steen','Dooley':'Dooley','Charles':'Charles',
        'as scheduled':'postpon|delay|cancel','Cornyn':'endors|support.*Talarico'}
    selected=[r for r in targets if not any(w in r['question'] for w in ('House','Suez Canal','Anthropic'))]
    timelines={r['event_key']:[] for r in selected}
    for t in rows(path):
        if t['event_key'] in timelines:
            timelines[t['event_key']].append(t)
    derived=[]
    searches=[]
    for r in selected:
        query,=[v for k,v in queries.items() if k in r['question']]
        cutoff=min(stamp(r[f]) for f in ('crowd_observed_at_utc','as_of_utc'))
        eligible=sorted([t for t in timelines[r['event_key']] if stamp(t['public_at_utc'])<cutoff],key=lambda t:t['public_at_utc'])
        hits=[t for t in eligible if re.search(query,t['text'],re.I) and re.search(r'\d',t['text'])]
        novel=[t['entry_id'] for t in hits if t['text'] not in prompts[r['checkpoint_id']]]
        feature=derive(r,eligible)
        if feature:
            derived.append(dict(**base(r),**feature))
        reason='No numeric match outside prompt in event archive under this query.'
        if novel:
            reason=next(v for k,v in {
                'Kostyantynivka':'Population, industry history or naming conventions do not establish territorial control.',
                'Cuba':'Venezuela context does not quantify a Cuba intervention.',
                'Cornyn':'Outside spending on Paxton does not measure a personal endorsement.',
                'ceasefire':'Meeting chronology is not a new quantitative ceasefire measure.',
                'Dooley':'Older polling rows and aggregates are superseded by polling already visible. Avoid double counting.',
                'Charles':'Earlier survey entries may repeat the same fieldwork under name variants. Withhold as independent observations.'
            }.items() if k in r['question'])
        searches.append(dict(**base(r),query=query,prior_archive_rows=len(eligible),numeric_matches=len(hits),
                             outside_prompt=novel,derived=bool(feature),reason=reason,status='screened_out' if novel else 'no_new_archive_match'))
    assert len(searches)==99
    save('archive_search_batch58.jsonl',searches)
    save('derived_batch58.jsonl',derived)
    print(Counter(r['feature'] for r in derived),Counter(r['status'] for r in searches))
    outcomes={}
    for name in ('house_aggregate_batch56.jsonl','publisher_context_batch57.jsonl','archive_search_batch58.jsonl'):
        for i,item in enumerate(rows(HERE/name),1):
            k=item['checkpoint_id']
            assert k not in outcomes
            outcomes[k]=dict(search=f'{name}:{i}',result=item['status'])
    assert set(outcomes)=={r['checkpoint_id'] for r in targets}
    for i,item in enumerate(derived,1):
        outcomes[item['checkpoint_id']]['derived']=f'derived_batch58.jsonl:{i}'
    save('post_search.jsonl',[dict(checkpoint_id=r['checkpoint_id'],event_key=r['event_key'],
        baseline=r['status'],**outcomes.get(r['checkpoint_id'],dict(result='integrated' if r['status']=='integrated' else 'batch_1_to_55_candidate')))
        for r in rows(HERE/'reconciliation.jsonl')])

if __name__=='__main__':
    archive(Path(sys.argv[2]))
