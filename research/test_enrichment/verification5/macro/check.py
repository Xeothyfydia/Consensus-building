import concurrent.futures, datetime, hashlib, html, json, pathlib, re, subprocess, sys

if not __debug__:
    raise RuntimeError("Run with assertions enabled")

here = pathlib.Path(__file__).resolve().parent
rows = [json.loads(x) for x in (here.parent.parent/'macro/facts.jsonl').read_text().splitlines()]
assert len(rows) == 62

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

def read(path,pdf):
    if pdf:
        doc=subprocess.check_output(['pdftotext','-f','1','-l','1',path,'-']).decode()
    else:
        doc=re.sub('<(script|style).*?</\\1>','',path.read_text(),flags=re.S)
        doc=html.unescape(re.sub('<[^>]*>',' ',doc))
    return ' '.join(doc.split())


def check(r):
    url=r['url']
    path=files[url]
    t=read(path,url.endswith('pdf'))
    value=r['value']
    series=r['series']
    period=r['period']
    proof=r['proof']
    assert proof.lower() in t.lower(), 'quote'
    date=datetime.date.fromisoformat(r['published_by'][:10])
    assert r['published_by']==date.isoformat()+'T23:59:59Z'
    us=date.strftime('%B %-d, %Y')
    uk=date.strftime('%-d %B %Y')
    assert r['unit']==('votes out of 9' if 'England' in series else '% SAAR' if 'GDP' in series else '%')
    direction='decreased' if value<0 else 'increased'
    if 'bls.gov' in url:
        assert re.search('embargoed until.{0,100}'+us,t,re.I)
        assert date.strftime('%m%d%Y') in url
        month=datetime.datetime.strptime(period,'%Y-%m').strftime('%B %Y').upper()
        if 'empsit' in url:
            assert re.search('THE EMPLOYMENT SITUATION --? '+month,t,re.I) and 'unemployment' in series
            table=t.split('Summary table A. Household data, seasonally adjusted')[1]
            numbers=table.split('Unemployment rates Total, 16 years and over ')[1].split()[:5]
            assert float(numbers[3])==value and f'{value} percent' in proof
        else:
            assert 'CONSUMER PRICE INDEX - '+month in t and 'CPI-U' in series
            table=t.split('Table A. Percent changes in CPI')[1]
            if 'excluding' in series:
                numbers=table.split('All items less food and energy ')[1].split()[:8]
                assert float(numbers[-1])==value and f'rose {value} percent over the year' in proof
            else:
                numbers=table.split('All items ')[1].split()[:8]
                assert float(numbers[-2])==value and f'{direction} {abs(value)} percent' in proof
        return 'Table A '+' '.join(numbers)
    if 'bea.gov' in url:
        assert 'EMBARGOED UNTIL RELEASE' in t[:100] and us in t[:100]
        year,q=period.split('Q')
        quarter={'1':'first','2':'second'}[q]
        vintage=series.split(', ')[1]
        assert vintage.lower() in t[:800].lower()
        assert f'{direction} at an annual rate of {abs(value)} percent in the {quarter} quarter of {year}' in proof
        return vintage
    assert period==date.isoformat()
    if 'bankofengland' in url:
        assert 'Published on '+date.strftime('%d %B %Y') in t and 'England' in series
        names='Andrew Bailey, Chair Sarah Breeden Swati Dhingra Megan Greene Clare Lombardelli Catherine L Mann Huw Pill Dave Ramsden Alan Taylor'
        assert 'members of the Committee were present: '+names in t
        assert 'to maintain Bank Rate at 3.75%' in proof
        assert ('voted unanimously' if value==9 else f'majority of {value}–{9-value}') in proof
        return '9 members present. Corrections '+str(sorted(set(re.findall(r'Correction made on [^.]+',t))))
    if 'bankofcanada' in url:
        assert 'Canada' in series and 'Ottawa, Ontario '+us in t
        assert f'held its target for the overnight rate at {value}%' in proof
        return 'Overnight target'
    assert 'Australia' in series and 'Date '+uk in t
    assert 'cash rate target' in proof and proof.endswith(f'{value:.2f} per cent')
    return 'Cash rate target'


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
