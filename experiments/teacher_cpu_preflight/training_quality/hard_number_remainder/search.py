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
