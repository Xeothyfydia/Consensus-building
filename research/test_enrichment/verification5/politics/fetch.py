import json, subprocess, concurrent.futures, pathlib
base=pathlib.Path(__file__).resolve().parent
cache=pathlib.Path('/tmp/checkpolitics')
cache.mkdir(exist_ok=True)
facts=[json.loads(s) for domain in ('intl3','us3') for s in (base/'../..'/domain/'facts.jsonl').read_text().splitlines()]
urls={}
for i,f in enumerate(facts,1):
    urls.setdefault(f['url'],i)
for i in (1,2,10,25):
    urls["https://"+facts[i-1]["proof"].split("https://")[-1].split()[0]]=100+i
def fetch(url):
    dest=cache/str(urls[url])
    print(dest,subprocess.run(['curl','-fLsS','--retry','1','--max-time','25','-D',str(dest)+'.headers','-o',str(dest),'-w','%{http_code} %{size_download}',url],check=True,capture_output=True,text=True).stdout,flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(10) as pool:
        list(pool.map(fetch,urls))
