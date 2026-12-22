import concurrent.futures, datetime, hashlib, html, json, pathlib, re, subprocess, sys

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

here = pathlib.Path(__file__).resolve().parent
rows = [json.loads(x) for x in (here.parent.parent/'fiscal3/facts.jsonl').read_text().splitlines()]
assert len(rows) == 38

cache = pathlib.Path(sys.argv[1])
cache.mkdir(exist_ok=True, parents=True)
def urls(row):
    return re.findall('https://[^ ]+',row['url']+' '+row['proof'])
def fetch(url):
    path=cache/hashlib.sha256(url.encode()).hexdigest()
    if not path.exists():
        p=subprocess.run(['curl','-fsSL','--max-time','25','--retry','1',url],capture_output=True)
        if p.returncode:
            print(url,p.stderr)
            return url,None
        path.write_bytes(p.stdout)
    return url,path
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    files=dict(pool.map(fetch,sorted({u for r in rows for u in urls(r)})))

def check(row):
    links = urls(row)
    source = files[links[0]]
    period, unit, value = (row[k] for k in ('period','unit','value'))
    bound = row['published_by']
    if source is None:
        raise RuntimeError('primary source unavailable')
    if links[0].endswith('.pdf'):
        pdf=subprocess.run(['pdftotext','-layout',str(source),'-'],capture_output=True,check=True).stdout.decode()
        summary=next(page for page in pdf.split('\f') if 'Table 3. Summary of Receipts' in page)
        month=datetime.datetime.strptime(period,'%Y-%m').strftime('%B %Y')
        assert month in summary and '[$ millions]' in summary and unit=='USD million'
        assert row['series']=='US Treasury monthly net customs duties'
        def amounts(page, label):
            line=next(line for line in page.splitlines() if line.strip().startswith(label))
            return [int(x.replace(',','')) for x in re.findall(r'-?\d[\d,]*',line)]
        duties=amounts(summary,'Customs Duties')
        detail=next(page for page in pdf.split('\f') if 'Table 4.' in page and 'Customs Duties' in page)
        gross, refunds, net=amounts(detail,'Customs Duties')[:3]
        assert duties[0]==net==value and abs(gross-refunds-net)<=1, (duties,gross,refunds,net)
        assert 'Customs Duties '+' '.join(f'{d:,}' for d in duties[:3])+'.' in row['proof']
        balance=amounts(summary,'Surplus (+) or Deficit (-)')[0]
        calendar=files[links[1]].read_text()
        match=re.search(r'\{"id":\d+,"ebaseId":322,',calendar)
        event=json.JSONDecoder().raw_decode(calendar[match.start():])[0]
        assert event['name']=='Federal Budget Balance' and event['currency']=='USD'
        date=datetime.datetime.fromtimestamp(event['dateline'],datetime.timezone.utc).date().isoformat()
        assert date+'T23:59:59Z'==bound
        assert event['actual'].endswith('B') and abs(round(float(event['actual'][:-1])*1000)-balance)<=50
        assert f"{event['actual']} on {event['date']} matches MTS balance {balance:,} million" in row['proof']
        return f"Table 4 gross {gross} refunds {refunds} net {net}, Table 3 customs {duties[0]} balance {balance}, calendar {event['actual']} {date}"
    page=source.read_text()
    body=' '.join(html.unescape(re.sub('<[^>]*>','',page)).split())
    if 'forbes.com.au' in links[0]:
        dates=[datetime.datetime.fromisoformat(re.search(f'"date{field}":"([^"]+)"',page)[1]) for field in ('Published','Modified')]
        assert dates[0].date().isoformat()==period and max(dates)==datetime.datetime.fromisoformat(bound)
        quote=row['proof'].split('. ',1)[1]
        assert quote in body and f'${value} billion' in quote and unit=='USD billion' and 'Musk' in quote, quote
        return quote
    day=re.search(r'2026-\d\d-\d\d \d\d:\d\d',body)[0][:10]
    archive=datetime.datetime.strptime(re.search(r'/t(\d{8})_',links[0])[1],'%Y%m%d').date().isoformat()
    assert max(day,archive)+'T23:59:59Z'==bound
    month=datetime.datetime.strptime(period,'%Y-%m').strftime('%B')
    series=row['series'].split(',')[0].removeprefix('China ')
    quote=f'In {month}, the {series} by industrial enterprises above the designated size was {value} million tons'
    assert quote in body and quote==row['proof'] and unit=='million metric tons',quote
    return quote

failures=0
for number,row in enumerate(rows,1):
    try:
        result=check(row)
    except Exception as exc:
        failures+=1
        result=f'ERROR {exc!r} at {exc.__traceback__.tb_next.tb_lineno}'
    print(number,row['period'],row['published_by'],result,*[p.name+':'+hashlib.sha256(p.read_bytes()).hexdigest() if p else 'missing' for p in map(files.get,urls(row))])
sys.exit(bool(failures))
