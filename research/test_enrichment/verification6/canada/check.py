import re,html
from fetch import *
def extract(i):
    src=(cache/str(i)).read_text(errors='replace')
    src=re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ',src)
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ',src)).split())

from datetime import datetime,timedelta
from collections import Counter
from hashlib import sha256
import sys

# First line per article. Quebec columns are PQ, CAQ, PLQ in this order.
# Compare with the current question, avoiding prior waves cited on the same page.
sources={
56:([48,39],'Olivia Chow leading Brad Bradford 48% to 39% among decided and leaning voters'),
58:([47,40],'Chow receives 47%, Bradford 40%'),
60:([50,39],'Chow receives 50%, Bradford receives 39%'),
62:([49,38],'Chow receives 49%, Bradford receives 38%'),
64:([47,40],'Chow receives 47%, Bradford receives 40%'),
66:([49,41],'Chow would receive 49% among decided and leaning voters, followed by Bradford at 41%'),
68:([36,11],'Sutcliffe leads at 36%, followed by Lawson at 26%, Leiper at 25%, Saravanamuttoo at 11%'),
70:([38,8],'Sutcliffe leads at 38%, followed by Leiper at 31%, Lawson at 21%, Saravanamuttoo at 8%'),
72:([49,40],'Chow would receive 49% among decided voters, followed by Bradford at 40%'),
74:([37,5],'with Tierney included on the ballot, Sutcliffe leads with 37%, followed by Jeff Leiper at 32%, Alex Lawson at 14%, Tierney at 11%, Neil Saravanamuttoo at 5%'),
76:([50,37],'among decided voters, Olivia Chow would receive 50% support, followed by Brad Bradford at 37%'),
78:([32,16,32],'PQ would receive 32% of the decided and leaning vote, followed by the Liberals at 32%, the CAQ at 16%'),
83:([46,35],'Olivia Chow would lead with 46% support, followed by Brad Bradford at 35%'),
85:([44,26],'Chow 44%, Bradford 26%, Ford 16%'),
87:([30,22,28],'Parti Québécois remains in the lead with 30%|Quebec Liberal Party is close behind at 28%|Coalition Avenir Québec has climbed back to 22%'),
92:([30,21,27],'Parti Québécois leads with 30% of voting intentions among decided voters, followed by the PLQ at 27%, the CAQ at 21%'),
97:([30,23,23],'Parti Québécois remains in the lead at 30%|CAQ rises to 23%|PLQ slips slightly to 23%'),
102:([29,24,22],'Parti Québécois in the lead at 29%, followed by the CAQ at 24%, the Quebec Liberal Party at 22%'),
107:([29,21,23],'PQ remains in first place with 29%|Parti libéral du Québec moves into second place at 23%|Coalition Avenir Québec drops two points to 21%'),
108:([24],'24% support beginning the legal process toward a binding separation referendum'),
109:([23],'23% favour beginning the legal process toward a future binding referendum on separation')}
notes={
70:'Local dateline June 18. Page edited July 7.',
72:'July 6 dateline. Intro includes leaners. Numeric sentence and linked tables p. 2 specify decided voters only. Inclusion of leaners is uncertain.',
74:'Tierney included. The alternative scenario gives Sutcliffe 42%.',
76:'Decided voters. All-voter shares are 38% and 28%.',
78:'Rounded provincial shares. Federal question excluded.',
85:'Ford included. Linked report p. 8 decided and leaning, versus all voters p. 9.',
87:'Linked French report excludes non-choices from decided shares. Page edited June 3.',
97:'Linked French report excludes non-choices from decided shares.',
108:'Legal process question, distinct from directly favouring separation.',
109:'Legal process question, distinct from directly favouring separation.'}

def rows(filename):
    return [json.loads(l) for l in (base/'../..'/filename).read_text().splitlines()]
def labels(i):
    if i in (68,70,74): return ['Mark Sutcliffe','Neil Saravanamuttoo']
    if i in (78,87,92,97,102,107): return ['Parti Québécois','Coalition Avenir Québec','Quebec Liberal Party']
    if i>=108: return ['beginning the legal process']
    return ['Olivia Chow','Brad Bradford']
dt=datetime.fromisoformat
inv=rows('inventory.jsonl')
supp={s['checkpoint_id']:s['supplement'] for s in rows('supplements.jsonl')}
seen=set()
status=Counter()
assert __debug__ and set(sources)==set(urls.values())
for line,f in enumerate(facts[55:],56):
    i=urls[f['url']]
    values,anchor=sources[i]
    idx,=[k for k,name in enumerate(labels(i)) if name in f['series']]
    v=values[idx]
    raw=(cache/str(i)).read_bytes()
    t=extract(i)
    def timestamp(key):
        m=re.search('article:'+key+'_time" content="([^"]+)"',raw.decode())
        return m[1] if m else None
    pub=timestamp('published')
    mod=timestamp('modified')
    field=re.search('from ([^,.]{2,45}, 2026)',t)[1]
    assert all(a in t for a in anchor.split('|')),i
    if i<87 and i!=76: assert 'decided and leaning' in t.lower()
    assert f['value']==v and f['unit']=='%' and dt(pub).date().isoformat()==f['period'],line
    bound=dt(f['published_by'])
    assert bound==dt(f['period']+'T12:00:00+00:00')+timedelta(days=1)
    ids={c['checkpoint_id'] for c in inv if c['event_key']==f['event_key'] and bound<dt(c['crowd_observed_at_utc']) and bound+timedelta(days=1)<=dt(c['as_of_utc'])}
    assert ids and ids=={k for k,s in supp.items() if f in s},line
    seen.update(ids)
    after=[c['checkpoint_id'] for c in inv if c['checkpoint_id'] in ids and mod and dt(mod)>=dt(c['crowd_observed_at_utc'])]
    s='partial' if i==72 else 'matched'
    status[s]+=1
    note=notes.get(i,'')
    details=f"{labels(i)[idx]} {v}%. Fieldwork {field}. {note}".rstrip()
    print(json.dumps(dict(line=line,url=f['url'],value=f['value'],status=s,details=details,period=f['period'],published=pub,modified=mod,eligible=len(ids),quotes_before_edit=after,anchor=anchor,sha256=sha256(raw).hexdigest()),ensure_ascii=False))
print(status,len(seen),file=sys.stderr)
