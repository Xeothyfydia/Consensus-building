import concurrent.futures, datetime, hashlib, html, json, pathlib, re, subprocess, sys

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

here = pathlib.Path(__file__).resolve().parent
rows = [json.loads(x) for x in (here.parent.parent/'price2/facts.jsonl').read_text().splitlines()]
assert len(rows) == 37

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

_,index_path=fetch('https://www.eia.gov/petroleum/supply/weekly/archive/index.php')
index=index_path.read_text()
print('Index SHA-256',hashlib.sha256(index_path.read_bytes()).hexdigest(),file=sys.stderr)

def check(row):
    url=row['url']
    path=files[url]
    date=datetime.date.fromisoformat(row['period'])
    stamp=datetime.datetime.fromisoformat(row['published_by'])
    if 'eia.gov' in url:
        assert row['unit']=='USD per barrel' and row['series']=='Cushing WTI spot price'
        archive=url.split('/')[-3]
        assert f'archive/2026/{archive}/wpsr_{archive}.php' in index
        release=datetime.date.fromisoformat(archive.replace('_','-'))
        metadata=subprocess.check_output(['pdfinfo','-isodates',path]).decode()
        mod=re.search(r'ModDate:\s+(\S+)',metadata)[1]
        assert datetime.datetime.fromisoformat(mod).date()==release
        assert stamp.date()==release+datetime.timedelta(days=1) and stamp.isoformat().endswith('T08:00:00+00:00')
        pdf=subprocess.check_output(['pdftotext','-layout',path,'-']).decode()
        assert 'Table 11. Spot Prices' in pdf and 'Crude Oil in Dollars per Barrel' in pdf
        lines=pdf.splitlines()
        i=max(n for n,line in enumerate(lines) if 'WTI - Cushing' in line)
        days=lines[i-3].split()
        amounts=lines[i].split()[-12:]
        assert len(days)==len(amounts)==12 and 'Crude Oil' in lines[i-1]
        assert all(re.fullmatch(r'\d+\.\d{2}|–',a) for a in amounts)
        numeric=[(day,a) for day,a in zip(days[2:],amounts[2:]) if a!='–']
        day,price=numeric[-1]
        assert day==date.strftime('%-m/%-d') and date.year==release.year and date<release
        assert float(price)==row['value'] and f'{day} column {price}' in row['proof']
        return f'PDF {mod} final daily cells '+str(list(zip(days[-2:],amounts[-2:])))
    page=path.read_text()
    pub,mod=[datetime.datetime.fromisoformat(re.search(f'"date{key}":"([^"]+)"',page)[1]) for key in ('Published','Modified')]
    assert pub.date()==date and date.weekday()==6 and pub<=mod==stamp
    title=row['series'].removesuffix(' estimated cumulative domestic gross')
    assert title in ('Michael','The Super Mario Galaxy Movie') and row['unit']=='USD'
    assert 'Domestic Gross' in page
    table=next(t for t in re.findall(r'<table\b.*?</table>',page,re.S) if 'Cume' in t)
    data=[[' '.join(html.unescape(re.sub('<[^>]*>','',cell)).split()) for cell in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>',tr,re.S)] for tr in re.findall(r'<tr\b.*?</tr>',table,re.S)]
    header=next(line for line in data if 'Cume' in line)
    printed='Super Mario Galaxy Movie, The' if date.isoformat()=='2026-04-12' and title.startswith('The ') else title
    (line,)=[line for line in data if line and line[header.index('Title')]==printed]
    total=line[header.index('Cume')]
    assert total==f"${row['value']:,}" and total in row['proof']
    return f'{printed} Cume {total} published {pub.isoformat()}'


failures=0
for number,row in enumerate(rows,1):
    try:
        result=check(row)
    except Exception as exc:
        failures+=1
        result=f'ERROR {exc!r} at {exc.__traceback__.tb_next.tb_lineno}'
    path=files[row['url']]
    digest=hashlib.sha256(path.read_bytes()).hexdigest() if path else 'missing'
    print(number,row['period'],row['published_by'],row['value'],result,digest,sep='\t')
sys.exit(bool(failures))
