import tempfile
cache=tempfile.TemporaryDirectory()
import datetime as dt,re,html,json,hashlib,urllib.request,concurrent.futures
from pathlib import Path
def fetch(i):
 day=dt.date(2026,5,2)+dt.timedelta(days=7*i)
 url=f'https://www.billboard.com/charts/top-streaming-albums/{day}/'
 p=Path(cache.name)/(str(day)+'.html')
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=18).read())
 raw=p.read_bytes()
 page=raw.decode()
 assert day.strftime('Week of %B %-d, %Y') in page
 rows=page.split('class="o-chart-results-list-row-container')[1:]
 titles=[]
 for row in rows:
  title=html.unescape(re.search(r'<h3 id="title-of-a-story"[^>]*>(.*?)</h3>',row,re.S)[1].strip())
  titles.append(title)
 assert len(titles)==50,len(titles)
 assert titles.count("I'm The Problem")==1
 rank=titles.index("I'm The Problem")+1
 assert 'Morgan Wallen' in rows[rank-1]
 assert int(re.search(r"<span[^>]*>\s*(\d+)\s*</span>",rows[rank-1])[1])==rank
 return dict(date=str(day),rank=rank,url=url,sha256=hashlib.sha256(raw).hexdigest())
if __name__=='__main__':
 expected=[json.loads(line) for line in Path(__file__).with_name('ranks.jsonl').read_text().splitlines()]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  for item,record in zip(pool.map(fetch,range(28)),expected,strict=True):
   assert all(item[k]==record[k] for k in ('date','rank','url'))
   print(item['date'],item['rank'],'original bytes' if item==record else 'page changed')
