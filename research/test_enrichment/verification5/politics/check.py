import re,html
from fetch import *
def extract(i):
    path=cache/str(i)
    if i in (1,2,3,4,10,20,125):
        return subprocess.check_output(['pdftotext','-layout',str(path),'-'],text=True)
    src=path.read_text(errors='replace')
    src=re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ',src)
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ',src)).split())

from datetime import datetime,timedelta,timezone
from hashlib import sha256
from collections import defaultdict
from email.utils import parsedate_to_datetime
dt=datetime.fromisoformat
def read(i):
    return ' '.join(extract(i).split())
def metadata(i,key):
    raw=(cache/str(i)).read_text(errors='replace')
    m=re.search(key+r"""["'](?: content=|\s*:\s*)["'](\d{4}-[^"']+)""",raw)
    return m[1] if m else None

def rows(name):
    return [json.loads(l) for l in (base/'../..'/name).read_text().splitlines()]
inv=rows('inventory.jsonl')
supp={s['checkpoint_id']:s['supplement'] for s in rows('supplements.jsonl')}
seen=defaultdict(set)
assert __debug__
values=[54,52,10,9,45.1,46.4,30,41.4,10,14,43,40.6,41.3,40,44,47,44,28,40,25,41,35,520753,541531,17,49,79,106,117,195,216]
anchors=[
'28. [likely voters only] A proposed citizens’ initiative',
'27. [likely voters only] Proposition 40',
'Raphaël Glucksmann 10 10 11','Raphaël Glucksmann 9 10 12',
'Srpska napredna stranka - 45,1 odsto','SNS sa Vučićem na 46,4%',
'30% отговарят, че със сигурност биха гласували за Илияна Йотова',
'Илияна Йотова – Кирил Вълчев с 41,4%',
'10% saying they would vote for ActionSA','ACTIONSA 14% 11% 13%',
'Earls leading Sarah Stevens 43-40','Earls garnering 40.6%',
'Antia Earls (41.3%)','Earls holding a five-point advantage (40 to 35)',
'Earls leads Sarah Stevens 44-42','Earls leads Republican Sarah Stevens 47% to 36%',
'Earls has 44% support','28% of those polled supported the redistricting question',
'40% of likely voters would vote for an amendment',
'Do you plan to vote for or against Question 3 this November? For: 25 percent',
'adopting a new congressional district map, 41% support it',
'Proposition A: 35% yes, 32% no',
'Wilson has a slight edge in Montana contributions, $541,531 to Eddy’s $520,753']
assert 'cumulative lists of such names available each day for public inspection' in read(125)
roster=read(25)
assert 'H.Res. 1430' in roster
pairs=re.findall(r'(\d+)\. [^0-9]{1,170}.{0,35}? (08/31/2026|09/(?:0[1-3]|1[4-6])/2026) 00:00:00',roster)
assert [int(i) for i,d in pairs]==list(range(1,217))
dates={datetime.strptime(d,'%m/%d/%Y').date().isoformat():int(i) for i,d in pairs}
assert list(dates.values())==values[24:]
literal={4:('14 septembre 2026','2026-09-14'),20:('Wednesday, October 7, 2026','2026-10-07'),21:('03/17/2026','2026-03-17'),22:('09/10/2026','2026-09-10')}
for n,(f,v) in enumerate(zip(facts,values,strict=True),1):
    i=urls[f['url']]
    t=read(i)
    a=anchors[i-1] if i!=25 else f'Last serial {dates[f["period"]]}'
    if i!=25: assert a in t,(i,a)
    k=100+i if i in (1,2,10) else i
    mod=metadata(k,'dateModified') if k not in (3,4,20) else None
    if i in literal:
        phrase,date=literal[i]
        assert phrase in t
        stamp=date
    elif i==3:
        stamp=parsedate_to_datetime(re.search('(?im)^last-modified: (.+)',(cache/'3.headers').read_text())[1]).isoformat()
    elif i==25:
        stamp=list(dates)[n-25]
    else:
        stamp=metadata(k,'datePublished')
    if i in (1,2):
        for doc in (t,read(k)):
            assert str(v)+'% yes' in doc.split(a)[1][:1250]
    if i==10:
        assert '4 September 2026' in t and a in t.split('Johannesburg Tshwane')[-1][:550]
    if i in (18,19): assert '600 likely voters' in t
    if i==18: assert 'Sept. 10-13' in t
    if i==19: assert 'Sept. 8-10' in t
    if i==9: assert '504 respondents in Johannesburg' in t
    day=dt(stamp).astimezone(timezone.utc).date().isoformat() if i in (1,2) else stamp[:10]
    assert day==f['period'] and v==f['value'],(n,day)
    assert f['unit']==('%' if n<=22 else 'USD' if n<=24 else 'signatures')
    bound=dt(f['published_by'])
    assert bound==dt((mod[:10] if i==23 else day)+'T12:00:00+00:00')+timedelta(days=1)
    ids={c['checkpoint_id'] for c in inv if c['event_key']==f['event_key'] and bound<dt(c['crowd_observed_at_utc']) and bound+timedelta(days=1)<=dt(c['as_of_utc'])}
    assert ids and ids=={key for key,s in supp.items() if f in s},n
    domain='intl3' if n<=10 else 'us3'
    seen[domain].update(ids)
    print(json.dumps(dict(domain=domain,line=n if n<=10 else n-10,url=f['url'],date_evidence=stamp,modified=mod,value=v,anchor=a,eligible=len(ids),sha256=sha256((cache/str(i)).read_bytes()).hexdigest()),ensure_ascii=False))
import sys
print({k:len(v) for k,v in seen.items()},file=sys.stderr)
