from datetime import datetime as DT,timedelta as TD
import json,re,subprocess,concurrent.futures
inventory=list(map(json.loads,open('../inventory.jsonl')))
def get(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','20','--retry','2',url])
def observation(prefix,series,value,unit,day,pub,url,proof):
    rows=[r for r in inventory if r['family'].startswith(prefix)]
    key,={r['event_key'] for r in rows}
    if any(pub<DT.fromisoformat(r['crowd_observed_at_utc']) and pub+TD(days=1)<=DT.fromisoformat(r['as_of_utc']) for r in rows):
        return dict(event_key=key,series=series,value=value,unit=unit,period=str(day),published_by=pub.isoformat().replace('+00:00','Z'),url=url,proof=proof)
def report(stamp):
    base='https://www.eia.gov/petroleum/supply/weekly/archive/'
    url=base+'2026/'+stamp+'/pdf/table11.pdf'
    data=get(url)
    meta=subprocess.check_output(['pdfinfo','-isodates','-'],input=data).decode()
    date=stamp.replace('_','-')
    assert re.search(r'ModDate:\s+'+date,meta)
    s=subprocess.check_output(['pdftotext','-layout','-','-'],input=data).decode()
    dates=re.findall(r'\b\d+/\d+\b',s)
    line=[l for l in s.splitlines() if 'WTI - Cushing' in l][-1]
    vals=line.split()[4:]
    assert len(dates)==len(vals)==12,(dates,vals)
    pub=DT.fromisoformat(date+'T08:00:00+00:00')+TD(days=1)
    for d,v in reversed(list(zip(dates,vals))):
        if re.fullmatch(r'\d+\.\d\d',v):
            day=DT.strptime('2026/'+d,'%Y/%m/%d').date()
            assert 4<=(pub.date()-day).days<=9
            return observation('wti','Cushing WTI spot price',float(v),'USD per barrel',day,pub,url,f'EIA Weekly Petroleum Status Report {date}, Table 11 daily WTI - Cushing, {d} column {v}. Archive and PDF modification dates agree. Spot proxy only.')
dates=sorted(set(re.findall('archive/2026/(2026_.._..)/wpsr',get('https://www.eia.gov/petroleum/supply/weekly/archive/index.php').decode())))
with concurrent.futures.ThreadPoolExecutor(5) as ex:
    jobs={d:ex.submit(report,d) for d in dates if '2026_04_01'<=d<='2026_10_08'}
    results=[]
    for d,j in jobs.items():
        try:results.append(j.result())
        except Exception as e:print(d,e)
print(len(results))
with open('facts.jsonl','w') as f:
    for r in results:
        if r: print(json.dumps(r),file=f)
import html
def box(url):
    s=get(url).decode()
    day=DT.fromisoformat(re.search('datePublished":"([^"]+)',s)[1]).date()
    pub=DT.fromisoformat(re.search('dateModified":"([^"]+)',s)[1])
    assert day.weekday()==6 and day<=pub.date()
    t=' '.join(html.unescape(re.sub('<[^>]+>',' ',s[s.find('<h1'):])).split()).split('Total 3-Day Domestic Gross')[1][:1600]
    out=[]
    for movie in ['Michael','Super Mario Galaxy Movie']:
        if movie not in t:continue
        if movie=='Michael' and 'Michael Lionsgate ' not in t:continue
        row=t.split(movie)[1]
        vals=re.findall(r'\$ *([0-9,]+)',row[:76])
        if day.isoformat()=='2026-03-22':
            assert 'Domestic Total' in t and vals[0]==vals[2]
            val=vals[2]
        else:
            assert 'Estimated Weekend Gross Cume' in t
            val=vals[1]
        name=('The '+movie if movie.startswith('Super') else movie)
        out.append(observation('us-box',name+' estimated cumulative domestic gross',int(val.replace(',','')),'USD',day,pub,url,f'Boxoffice Pro weekend table for {day}, {movie}, cumulative domestic estimate ${val}. Visibility uses article dateModified.'))
    return out
with concurrent.futures.ThreadPoolExecutor(4) as ex:
    estimates=[r for rows in ex.map(box,open('articles.txt').read().splitlines()) for r in rows if r]
with open('facts.jsonl','a') as f:
    for r in sorted(estimates,key=lambda x:x['period']):print(json.dumps(r),file=f)
print(len(estimates))
