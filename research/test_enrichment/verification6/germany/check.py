"""Recheck only the cited polling rows, indexed by release anchor."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,sys,html,hashlib,re,subprocess
from functools import cache

root=Path(__file__).resolve().parents[2]
dest=Path(sys.argv[1])
dest.mkdir(exist_ok=True,parents=True)

def cells(tag,text):
    return [' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split()) for s in re.findall('<'+tag+r'\b[^>]*>(.*?)</'+tag+'>',text,re.S|re.I)]

@cache
def page(url):
    path=dest/Path(url).stem
    if not path.exists():
        raw=subprocess.check_output(['curl','-fsSL','--retry','3',url])
        path.write_bytes(raw)
    raw=path.read_bytes()
    text=raw.decode()
    headers=cells('th',text)
    assert headers[:4]==['Institut','Auftraggeber','Befragte','Datum']
    return text,headers[:headers.index('Sonstige')+1],hashlib.sha256(raw).hexdigest()

def norm(s):
    return re.sub(r'\s+','',s).replace('\xad','').lower()

for i,x in enumerate(map(json.loads,(root/'elections/facts.jsonl').read_text().splitlines()),1):
    if 'www.wahlrecht.de/' not in x['url']:continue
    url,anchor=x['url'].split('#')
    text,headers,digest=page(url)
    m=re.findall(r'<tr\b[^>]*\bid="'+re.escape(anchor)+r'"[^>]*>(.*?)</tr>',text,re.S)
    assert len(m)==1,anchor
    row=cells('td',m[0])
    state,poll,party=re.fullmatch(r'(.+) state poll \((.+)\), (.+) voting intention',x['series']).groups()
    assert {'Berlin':'berlin','Saxony-Anhalt':'sachsen-anhalt','Mecklenburg-Vorpommern':'mecklenburg-vorpommern'}[state]==Path(url).stem
    day=datetime.strptime(row[3],'%d.%m.%Y').replace(tzinfo=timezone.utc)
    col=headers.index(party)
    value=float(row[col].replace('%','').replace(',','.').strip())
    checks={'value':value==x['value'],'unit':'%' in row[col] and x['unit']=='%',
            'pollster':norm(row[0])==norm(poll),'survey':norm(row[2]) in norm(x['proof']),
            'period':day.date().isoformat()==x['period'],
            'bound':day+timedelta(hours=36)==datetime.fromisoformat(x['published_by'])}
    errors=[k for k,v in checks.items() if not v]
    print(json.dumps(dict(line=i,url=x['url'],value=x['value'],status='mismatch' if errors else 'matched',
        details=dict(survey=row[2],pollster=row[0],client=row[1],date=row[3],party=party,reading=row[col],failed=errors),sha256=digest),ensure_ascii=False))
