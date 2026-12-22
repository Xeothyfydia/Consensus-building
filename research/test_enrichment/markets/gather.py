import subprocess,json,re,html,zipfile,io,email.utils,concurrent.futures
from datetime import date,datetime,timezone,timedelta
inv=list(map(json.loads,open('../inventory.jsonl')))
facts=[]
def add(prefix,series,value,unit,d,url,proof,days):
    rows=[x for x in inv if x['family'].startswith(prefix)]
    key,={x['event_key'] for x in rows}
    pub=(d+timedelta(days=days)).isoformat()+'T00:00:00Z'
    if any(datetime.fromisoformat(pub)<min(datetime.fromisoformat(x[k]) for k in ('crowd_observed_at_utc','as_of_utc')) for x in rows):
        facts.append(dict(event_key=key,series=series,value=value,unit=unit,period=d.isoformat(),published_by=pub,url=url,proof=proof))
def fetch(url):
    return subprocess.check_output(['curl','-sfL','--max-time','12',url])
def table(url):
    return [' '.join(re.sub('<[^>]+>',' ',t).split()) for t in re.findall('(?is)<tr.*?</tr>',html.unescape(fetch(url).decode(errors='replace')))]
def sol(d):
    url=f'https://data.binance.vision/data/spot/daily/klines/SOLUSDT/1d/SOLUSDT-1d-{d}.zip'
    s=subprocess.check_output(['curl','-sf','-i',url])
    i=s.index(b'PK\x03\x04')
    mod=re.search(r'(?im)^last-modified: (.+)',s[:i].decode()).group(1).strip()
    if email.utils.parsedate_to_datetime(mod).date() > d+timedelta(days=1):return
    z=zipfile.ZipFile(io.BytesIO(s[i:]))
    vals=z.read(z.namelist()[0]).decode().strip().split(',')
    assert datetime.fromtimestamp(int(vals[0])/1e6,timezone.utc).date()==d
    add('solana','Binance SOL/USDT spot daily close',float(vals[4]),'USDT per SOL',d,url,f'Daily UTC kline CSV, close column 5. Archive Last-Modified {mod}.',2)
def box(w):
    url=f'https://www.boxofficemojo.com/weekend/2026W{w}/'
    rows=table(url)
    assert 'Total Gross' in rows[0]
    d=date.fromisocalendar(2026,w,7)
    for t in rows:
        for movie in ['The Super Mario Galaxy Movie','Project Hail Mary']:
            if movie in t and t.endswith('false'):
                price=re.findall(r'\$([0-9,]+)',t)[-1]
                add('us-box',movie+' domestic gross to date',int(price.replace(',','')),'USD',d,url,f'Box Office Mojo domestic weekend {w}, {movie}, Total Gross ${price}, Estimated false.',3)
with concurrent.futures.ThreadPoolExecutor(6) as ex:
    jobs=[ex.submit(sol,date(2026,4,19)+timedelta(weeks=i)) for i in range(21)]+[ex.submit(box,w) for w in range(12,19)]
    for job in jobs:
        try:job.result()
        except Exception as err:print(err)
url='https://chartexchange.com/symbol/nasdaq-nvda/historical/'
rows=table(url)
assert 'Open High Low Close' in rows[0]
for row in rows[1:]:
    if not row.startswith('2026-'):continue
    d=date.fromisoformat(row[:10])
    if d.weekday()==4 and d<date(2026,6,9):
        add('nvidia','NVIDIA (NVDA) closing share price',float(row.split()[4]),'USD per share',d,url,'ChartExchange NASDAQ NVDA historical data, Close column, '+row[:10]+'.',2)
url='https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=RWTC&f=D'
for row in table(url):
    if not row.startswith('2026 ') or len(row.split(' to '))!=2:continue
    start,end=row.split(' to ')
    m=re.fullmatch(r'([A-Za-z]+- *\d+) ((?:[\d.]+ ){4}[\d.]+)',end)
    if not m:continue
    d=datetime.strptime('2026 '+m[1].replace(' ',''),'%Y %b-%d').date()
    if d>=date(2026,4,1) and d.weekday()==4:
        add('wti','Cushing WTI spot price',float(row.split()[-1]),'USD per barrel',d,url,'EIA RWTC daily spot history, week of '+start+', Friday column. Spot proxy only.',14)
url='https://data.sec.gov/api/xbrl/companyconcept/CIK0001045810/dei/EntityCommonStockSharesOutstanding.json'
for x in json.loads(fetch(url))['units']['shares']:
    if '2025-11'<=x['filed']<'2026-06':
        d=date.fromisoformat(x['end'])
        add('nvidia','NVIDIA common shares outstanding',x['val'],'shares',d,url,
            f"SEC EntityCommonStockSharesOutstanding, {x['form']} {x['accn']} filed {x['filed']}.",
            (date.fromisoformat(x['filed'])-d).days+2)
facts.sort(key=lambda x:(x['series'],x['period']))
with open('facts.jsonl','w') as verified, open('proxies.jsonl','w') as proxies:
    for x in facts:
        print(json.dumps(x),file=verified if x['url'].startswith(('https://data.sec.gov/','https://data.binance.vision/')) else proxies)
