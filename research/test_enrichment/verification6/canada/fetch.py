import json, subprocess, concurrent.futures, pathlib
base=pathlib.Path(__file__).resolve().parent
cache=pathlib.Path('/tmp/canada6')
cache.mkdir(exist_ok=True)
facts=[json.loads(s) for s in (base/'../../elections/facts.jsonl').read_text().splitlines()]
urls={}
for i,f in enumerate(facts[55:],56):
    urls.setdefault(f['url'],i)
def fetch(url):
    dest=cache/str(urls[url])
    print(dest,subprocess.run(['curl','-fLsS','--retry','1','--max-time','25','-o',str(dest),'-w','%{http_code} %{size_download}',url],check=True,capture_output=True,text=True).stdout,flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(10) as pool:
        list(pool.map(fetch,urls))
