"""Independent, read-only input audit. See context_review.md for reproduction."""
import gzip
import hashlib
import html
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

here = Path(__file__).resolve().parent
canonical = Path(sys.argv[1])
cache = Path(sys.argv[2])
cache.mkdir(exist_ok=True)
assert __debug__


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(url):
    path = cache / url.split('/')[2]
    if not path.exists():
        subprocess.run(['curl', '-fsSL', '--retry', '2', url, '-o', path], check=True)
    return path


def norm(text):
    return ' '.join(text.split())


def pdf(path):
    return subprocess.check_output(['pdftotext', '-layout', path, '-'], text=True)


assert digest(canonical) == '8922d4a711ae3d6652d996dd8474614bc464b7d6dff1b890b53a7fdf2006e794'
with canonical.open() as stream:
    dates = {m['checkpoint_id']: m for m in map(json.loads, stream) if m['split']=='train'}
with gzip.open(here.parent/'train.jsonl.gz', 'rt') as stream:
    frozen = {m['checkpoint_id']: m for m in map(json.loads, stream)}
assert dates.keys() == frozen.keys() and len(frozen)==2071

house = 'https://historycms.house.gov/Institution/Election-Statistics/2024election/'
suez = 'https://unctad.org/system/files/official-document/osginf2024d2_en.pdf'
listing = 'https://unctad.org/publication/navigating-troubled-waters-impact-global-trade-disruption-shipping-routes-red-sea-black'
opus = 'https://www.anthropic.com/news/claude-opus-4-6'
clerk = pdf(fetch(house))
assert 'Published on March 10, 2025' in norm(clerk.split('\f')[0])
info = subprocess.check_output(['pdfinfo', '-isodates', fetch(house)], text=True)
parse = datetime.fromisoformat
assert parse(re.search(r'ModDate:\s*(\S+)', info)[1]) == parse('2025-03-19T15:53:10Z')
table, = [page for page in clerk.split('\f') if
          'Recapitulation of Votes Cast for United States Representatives, Election of November 5, 2024' in norm(page)]
assert 'State Republican Democratic Independent Libertarian Green Constitution Other Parties1 Write-in Total' in norm(table)
# Cache the listing separately from the PDF on the same host.
index = cache/'listing'
if not index.exists():
    subprocess.run(['curl','-fsSL','--retry','2',listing,'-o',index],check=True)
assert '22 Feb 2024' in index.read_text() and suez in index.read_text()
canal = norm(pdf(fetch(suez)).split('\f')[4])
announcement = norm(html.unescape(re.sub('<[^>]+>', ' ', fetch(opus).read_text())))
assert 'Published Feb 5, 2026' in announcement
bounds = {house: ('2025-03-11T03:59:59Z','2025-03-19T15:53:10Z'),
          suez: ('2024-02-23T12:00:00Z',)*2, opus: ('2026-02-06T12:00:00Z',)*2}
states = dict(OH='Ohio', VA='Virginia', FL='Florida', NC='North Carolina', TX='Texas', CA='California')


def review(r, ref):
    key = r['checkpoint_id']
    m, f = dates[key], frozen[key]
    assert m['input'].splitlines()[0] == 'Question: '+r['question']
    assert f['split']=='train' and f['crowd_probability']==m['crowd_probability']
    for field in ['event_key','as_of_utc']:
        assert r[field]==m[field]==f[field]
    assert r['crowd_observed_at_utc']==m['crowd_observed_at_utc']
    prompt = '\n'.join(msg['content'] for msg in f['messages'])
    e, = r['evidence']
    url = e['source_url']
    pub, avail = bounds[url]
    assert (pub,avail)==(e['published_at_utc'],e['available_at_utc'])
    tests = {name+'_before_'+target: parse(time)<parse(m[field])
             for name,time in [('publication',pub),('availability',avail)]
             for target,field in [('quote','crowd_observed_at_utc'),('checkpoint','as_of_utc')]}
    quote = norm(e['source_quote'])
    if url != opus:
        assert digest(fetch(url))==e['sha256']
    if url==house:
        district = re.search(r'([A-Z]{2})-\d+',r['question'])
        region = states[district[1]] if district else 'Total'
        assert district or 'majority' in r['question']
        line, = [norm(s) for s in table.splitlines() if s.strip().startswith(region+' ')]
        assert quote==line and e['observed']=='2024-11-05'
        counts = [int(x) for x in re.findall(r'\d+',line.replace(',',''))]
        assert sum(counts[:-1])==counts[-1]
        expected = dict(Republican=counts[0],Democratic=counts[1],total=counts[-1])
        assert f"{counts[0]:,} Republican and {counts[1]:,} Democratic votes out of {counts[-1]:,}" in e['text']
        assert (region+' statewide' if district else 'U.S. national') in e['text']
        decision = 'withhold_state_for_district' if district else 'withhold_votes_for_seats'
        pattern = '|'.join(map(str,expected.values()))
    elif url==suez:
        assert quote in canal and 'around 26,000 vessels' in quote and 'container ships (23 per cent' in quote
        assert '5,847 container ship transits' in prompt and e['observed']=='2023'
        expected = dict(approximate_vessels=26000,container_percent=23)
        decision = 'withhold_overlapping_baseline'
        pattern = r'26000|26\s*(?:k\b|thousand)|23\s*(?:%|per\s*cent)'
    else:
        assert 'On GDPval-AA' in announcement and quote in announcement and 'around 144 Elo points' in quote
        assert 'Text Arena (Overall)' in prompt and e['observed']=='2026-02-05'
        expected = dict(approximate_elo_lead=144)
        decision = 'withhold_other_benchmark'
        pattern = '144|GDPval'
    assert e['value']==expected
    novel = not re.search(pattern,prompt.replace(',',''),re.I)
    return dict(checkpoint_id=key,event_key=r['event_key'],candidate=ref,source_match=True,
                publication=pub,availability_proxy=avail,quote=m['crowd_observed_at_utc'],
                checkpoint=m['as_of_utc'],**tests,exact_values_absent=novel,
                decision=decision if novel and all(tests.values()) else 'withhold_date_or_duplicate')


audit = []
for filename in ['house_aggregate_batch56.jsonl','publisher_context_batch57.jsonl']:
    with (here/filename).open() as stream:
        audit.extend(review(json.loads(line), f'{filename}:{i}') for i,line in enumerate(stream,1))
assert len(audit)==len({a['checkpoint_id'] for a in audit})==119
assert {a['checkpoint_id'] for a in audit}=={p['checkpoint_id'] for p in
        map(json.loads,(here/'post_search.jsonl').read_text().splitlines()) if p['result']=='direct_context_candidate'}
print(Counter(a['decision'] for a in audit))
(here/'context_review.jsonl').write_text(''.join(json.dumps(a)+'\n' for a in audit))
