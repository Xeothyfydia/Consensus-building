import csv, datetime as dt, email.utils, hashlib, html, json, pathlib, re, subprocess, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from functools import lru_cache

if not __debug__:
    raise RuntimeError('Enable assertions')
root=pathlib.Path(__file__).resolve().parents[2]
cache=pathlib.Path(sys.argv[1])
cache.mkdir(exist_ok=True,parents=True)
rows=[(domain,i,json.loads(line)) for domain in ('company','markets')
      for i,line in enumerate((root/domain/'facts.jsonl').read_text().splitlines(),1)]
assert len(rows)==45

def concept(cik):
    return f'https://data.sec.gov/submissions/CIK{int(cik):010d}.json'

def fetch(url):
    path=cache/hashlib.sha256(url.encode()).hexdigest()
    if not path.exists():
        if 'sec.gov' in url:
            time.sleep(0.45)
        result=subprocess.run(['curl','-fsSL','--retry','1','--max-time','20','-D',str(path)+'.meta',url],capture_output=True)
        if result.returncode:
            print(url,result.stderr,file=sys.stderr)
            return url,None
        path.write_bytes(result.stdout)
    return url,path

urls={r['url'] for _,_,r in rows}|{concept(r['url'].split('/')[6]) for d,_,r in rows if d=='company'}
with ThreadPoolExecutor(3) as pool:
    files=dict(pool.map(fetch,sorted(urls)))
DAY=dt.timedelta(days=1)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def filing(cik,accession):
    path=files[concept(cik)]
    if path is None:
        raise LookupError('SEC submissions unavailable')
    recent=json.loads(path.read_text())['filings']['recent']
    i=next(i for i,a in enumerate(recent['accessionNumber']) if a.replace('-','')==accession.replace('-',''))
    doc={k:v[i] for k,v in recent.items()}
    return doc,sha(path)

def company(r,path):
    cik,accession,filename=r['url'].split('/')[-3:]
    t=' '.join(html.unescape(re.sub('<[^>]+>',' ',path.read_text())).split())
    prefix,quote=r['proof'].split('. ',1)
    n=t.index(quote)
    context=t[n-1800:n].lower()
    doc,h=filing(cik,accession)
    period=r['period']
    form=doc['form']
    filed=dt.date.fromisoformat(doc['filingDate'])
    end=dt.date.fromisoformat(doc['reportDate'])
    assert prefix==f'SEC {form} filed {filed}, {period}', 'form/date'
    assert r['published_by']==str(filed+DAY)+'T05:00:00Z','bound'
    if form!='8-K':
        assert doc['primaryDocument']==filename,'document'
    if cik=='1045810':
        if form=='8-K':
            assert period=='FY2026 Q4' and 'q4 fiscal 2026 summary gaap' in context and 'q4 fy26 q3 fy26' in context
        else:
            assert period[2:] in t[:80] and end.strftime('%b %-d, %Y').lower() in context
    elif 'Q' in period:
        assert period==f'{end.year}Q{end.month//3}' and end.month%3==0
    else:
        assert period==str(end)
    if cik in ('1045810','1664703','1819994'):
        if form!='8-K':
            assert 'three months ended' in context
        scale='million' if cik=='1045810' else 'thousand'
        assert 'in '+scale+'s' in context and r['unit']=='USD '+scale
        assert quote.split('$')[1].strip()[0].isdigit() if '$' in quote else quote.startswith('Research and development, net ')
    elif cik=='1769628':
        assert 'in millions' in context and r['unit']=='USD million'
        assert end.strftime('%B %-d, %Y').lower() in context
    elif cik=='1543151':
        assert 'in millions' in context and r['unit']==('million trips' if quote.startswith('Trips') else 'million consumers')
        if form=='10-K':
            assert 'In the fourth quarter of 2025, our MAPCs were 202 million' in t
        else:
            assert 'three months ended' in context
    elif cik=='1639920':
        assert 'in millions' in context and end.strftime('%B %-d, %Y').lower() in context and r['unit']=='million users'
    else:
        assert cik=='1713445' and 'million' in quote and end.strftime('%B %-d, %Y') in quote and r['unit']=='million users'
    nums=re.findall(r'[0-9][0-9,]*(?:\.\d+)?',quote)
    value=Decimal(nums[-1 if cik=='1543151' else 0].replace(',',''))
    assert value==Decimal(str(r['value'])),'value'
    return f"{form} {doc['accessionNumber']} filed {filed}. {period}. {quote}",h

def markets(r,path):
    period=dt.date.fromisoformat(r['period'])
    if r['url'].endswith('.zip'):
        assert r['unit']=='USDT per SOL'
        with zipfile.ZipFile(path) as z:
            name,=z.namelist()
            assert name==f'SOLUSDT-1d-{period}.csv'
            row,=csv.reader(z.read(name).decode().splitlines())
        start=(period-dt.date(1970,1,1)).days*86400000000
        assert len(row)==12 and int(row[0])==start and int(row[6])==start+86400000000-1
        assert Decimal(row[4])==Decimal(str(r['value'])),'close'
        meta=pathlib.Path(str(path)+'.meta').read_text()
        modified=re.findall(r'^last-modified: (.+)$',meta,re.M|re.I)[-1]
        assert r['proof'].endswith(modified+'.'),'modified header'
        assert period.weekday()==6 and email.utils.parsedate_to_datetime(modified).date()==period+DAY
        assert r['published_by']==str(period+2*DAY)+'T00:00:00Z'
        return f'UTC {period}, close {row[4]} USDT. Last-Modified {modified}',None
    data=json.loads(path.read_text())
    assert data['tag']=='EntityCommonStockSharesOutstanding' and r['unit']=='shares'
    acc=re.search(r'\d{10}-\d{2}-\d{6}',r['proof'])[0]
    entry,=[x for x in data['units']['shares'] if x['accn']==acc and x['end']==str(period)]
    assert entry['val']==r['value'],'shares'
    doc,h=filing(1045810,acc)
    filed=dt.date.fromisoformat(entry['filed'])
    assert doc['filingDate']==str(filed) and doc['form']==entry['form']
    assert r['proof'].endswith(f"{entry['form']} {acc} filed {filed}.")
    assert r['published_by']==str(filed+2*DAY)+'T00:00:00Z'
    return f"{entry['val']} shares as of {period}, {acc} filed {filed}",h

failed=0
for d,i,r in rows:
    path=files[r['url']]
    output=dict(domain=d,line=i,url=r['url'],value=r['value'],period=r['period'],published_by=r['published_by'])
    try:
        if path is None:
            raise FileNotFoundError('source unavailable')
        output['sha256']=sha(path)
        detail,extra=(company if d=='company' else markets)(r,path)
        if extra:
            output['submissions_sha256']=extra
        output.update(status='matched',details=detail)
    except Exception as exc:
        failed+=1
        status='unavailable' if path is None else 'mismatch' if isinstance(exc,AssertionError) else 'partial'
        tb=exc.__traceback__
        while tb.tb_next:
            tb=tb.tb_next
        output.update(status=status,details=f'{exc!r} on replay line {tb.tb_lineno}')
    print(json.dumps(output,ensure_ascii=False))
sys.exit(bool(failed))
