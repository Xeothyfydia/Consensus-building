"""Cache pinned public ForecastBench labels, separate from historical inputs."""
import concurrent.futures
import datetime as dt
import hashlib
import gzip
import json
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'work/simple_forecasting'
OUT=ROOT/'training_data/simple_forecasting_v1'

def main():
 CACHE.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
 # Reconstruct ignored original input caches on a fresh clone, with expected hashes.
 for proof in json.loads((ROOT/'training_data/numeric_baseline_v1/pinned_file_verification_DO_NOT_PROMPT.json').read_text()):
  dest=ROOT/proof['cache_file']
  if dest.exists() and hashlib.sha256(gzip.decompress(dest.read_bytes())).hexdigest()==proof['expected_sha256']:continue
  with urllib.request.urlopen(proof['url'],timeout=25) as response:raw=response.read(12000000)
  if hashlib.sha256(raw).hexdigest()!=proof['expected_sha256']:raise ValueError('Historical input checksum mismatch')
  dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(gzip.compress(raw))

 with urllib.request.urlopen('https://api.github.com/repos/forecastingresearch/forecastbench-datasets/commits/main',timeout=25) as r:commit=json.load(r)
 rev=commit['sha'];when=commit['commit']['committer']['date']
 dates=[r['round'] for r in json.loads((ROOT/'training_data/original_rounds.json').read_text())]
 def get(day):
  url=f'https://raw.githubusercontent.com/forecastingresearch/forecastbench-datasets/{rev}/datasets/resolution_sets/{day}_resolution_set.json'
  with urllib.request.urlopen(url,timeout=25) as r:raw=r.read(12000000)
  sha=hashlib.sha256(raw).hexdigest();p=CACHE/(sha+'.json');p.write_bytes(raw)
  return dict(round=day,url=url,sha256=sha,cache_file=str(p.relative_to(ROOT)),dataset_revision=rev,revision_committed_at=when,retrieved_at_utc=dt.datetime.now(dt.timezone.utc).isoformat())
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:proofs=list(pool.map(get,dates))
 (OUT/'resolution_source_manifest_DO_NOT_PROMPT.json').write_text(json.dumps(proofs,indent=2)+'\n')
 print('Verified pinned resolution files:',len(proofs))
if __name__=='__main__':main()
