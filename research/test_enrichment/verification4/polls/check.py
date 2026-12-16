import re,html
from fetch import *
def extract(i):
    path=cache/str(i)
    if i==19:
        return subprocess.check_output(['pdftotext','-layout',str(path),'-'],text=True)
    src=path.read_text(errors='replace')
    src=re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ',src)
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ',src)).split())

from datetime import datetime,timedelta
from functools import lru_cache
from hashlib import sha256

# Independent transcription in original source order. Each anchor identifies the
# relevant response, not simply a number that occurs elsewhere on the page.
anchors=[
'江啟臣對何欣純以39.4%領先25.8%',
'江啟臣代表國民黨參選，其支持度達51.0%，大幅領先民進黨籍何欣純的32.4%',
'(1)國民黨江啟臣 43.9% (2)民進黨何欣純 29.4%',
'江啟臣在對比民調中以41.8%支持度領先何欣純（20.1%）',
'40.6%支持江啟臣、24.4%支持何欣純',
'江啟臣支持度45.1%、民進黨何欣純為32.5%',
'何欣純支持度32.4%、江啟臣34.3%，司法正義黨洪麗華為1.1%',
'江啟臣支持度為39.8%，領先何欣純的28.7%',
'江啟臣38.3％支持度、何欣純28.1％',
'何欣純 支持度為41.1%，國民黨候選人 江啟臣 支持度30.4%',
'江啟臣支持度39.2%、何欣純30.0%、洪麗華1.3%',
'Ken Sim at 14%', 'incumbent Sim is first with 30 per cent',
'Kareem Allam at 12%', 'Allam and Fry with 19% each',
'Pete Fry leading the race for mayor with 18% support', 'Allam and Fry with 19% each',
'27% of Vancouverites think Sim and ABC may not have gotten everything right, but would keep their leadership',
'Keanin Loomis 38%',
'Caroline Elliott leads the field at 16%',
'Caroline Elliott leads at 15%',
'first choice leader is Caroline Elliott with just over 2 in 10 votes (21.2%)',
'Caroline Elliott is in first place (19%',
'Caroline Elliott leads the BC Conservative Party leadership race with 31% of first-choice support among party members',
'Lee Fairclough 1% 1% 5% 93%',
'Fairclough at 6%',
'approximately 55,000 eligible voters now registered',
'49 Prozent der Teilnahmewilligen würden derzeit zustimmen, 41 Prozent die Vorlage ablehnen. Weitere 10 Prozent sind unentschieden.'
]
values=[25.8,32.4,29.4,20.1,24.4,32.5,32.4,28.7,28.1,41.1,30,14,30,12,19,18,19,27,38,16,15,21.2,19,31,93,6,55000,49]
@lru_cache(None)
def read(i):
    t=extract(i)
    raw=(cache/str(i)).read_bytes()
    if i==19:
        assert 'Release Date: October 27, 2025' in t
        subprocess.run(['pdftoppm','-f','23','-l','23','-singlefile','-scale-to','2000','-png',str(cache/'19'),str(cache/'table')],check=True)
        t=subprocess.check_output(['tesseract',str(cache/'table.png'),'stdout','--psm','6'],text=True).split('All Female')[1]
        assert 'Undecided 17%' in t and 'Sample (Unweighted) 800' in t
        stamp='2025-10-27'
    elif i==22:
        assert 'Mainstreet Research March 23, 2026' in t and 'total sample of 2578' in t
        stamp='2026-03-23'
    else:
        stamp=re.search(r'(?:datePublished"\s*:\s*"|published_time" content=")(\d{4}-[^"]+)',raw.decode()).group(1)
    modified=re.search(rb'(?:dateModified"\s*:\s*"|modified_time" content=")(\d{4}-[^"]+)',raw)
    return t,stamp,sha256(raw).hexdigest(),modified[1].decode() if modified else None
def rows(name):
    return [json.loads(l) for l in (base/'../..'/name).read_text().splitlines()]
dt=datetime.fromisoformat
inv=rows('inventory.jsonl')
supp={s['checkpoint_id']:s['supplement'] for s in rows('supplements.jsonl')}
seen=set()
assert __debug__
for n,(f,a,v) in enumerate(zip(facts,anchors,values,strict=True),1):
    t,stamp,digest,modified=read(urls[f['url']])
    assert a in t and v==f['value'] and stamp[:10]==f['period'],n
    assert f['unit']==('eligible voters' if n==27 else '%')
    bound=dt(f['published_by'])
    assert bound==dt(stamp[:10]+'T12:00:00+00:00')+timedelta(days=1)
    ids={c['checkpoint_id'] for c in inv if c['event_key']==f['event_key'] and bound<dt(c['crowd_observed_at_utc']) and bound+timedelta(days=1)<=dt(c['as_of_utc'])}
    assert ids and ids=={k for k,s in supp.items() if f in s},n
    seen.update(ids)
    print(json.dumps(dict(line=n,url=f['url'],published=stamp,modified=modified,value=v,anchor=a,eligible=len(ids),sha256=digest),ensure_ascii=False))
assert len(seen)==31 and len(urls)==24
