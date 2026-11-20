"""Bounded public-source retrieval for individual event verification; no credentials."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request
ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'work/simple_forecasting/verification_sources'
MANIFEST=ROOT/'training_data/simple_forecasting_v1/verification/acquisitions_DO_NOT_PROMPT.json'

def fetch(url,purpose='outcome_or_discovery',max_bytes=12000000):
 CACHE.mkdir(parents=True,exist_ok=True)
 records=json.loads(MANIFEST.read_text()) if MANIFEST.exists() else []
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Consensus-building-research/1.0'}),timeout=25) as response:
   body=response.read(max_bytes+1);headers={k.lower():v for k,v in response.headers.items()};final=response.url
  if len(body)>max_bytes:raise ValueError('Response byte cap exceeded')
  sha=hashlib.sha256(body).hexdigest();path=CACHE/(sha+'.bin');path.write_bytes(body)
  record=dict(source_url=url,final_url=final,purpose=purpose,payload_file=str(path.relative_to(ROOT)),payload_sha256=sha,retrieved_at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),content_type=headers.get('content-type'),last_modified_claim=headers.get('last-modified'),status='retrieved_pending_body_review')
 except (OSError,ValueError) as e:
  record=dict(source_url=url,purpose=purpose,status='retrieval_failed',error=str(e),retrieved_at_utc=dt.datetime.now(dt.timezone.utc).isoformat())
 records.append(record);MANIFEST.write_text(json.dumps(records,indent=2)+'\n')
 return record

def main():
 p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('--purpose',default='outcome_or_discovery');args=p.parse_args();print(json.dumps(fetch(args.url,args.purpose)))
if __name__=='__main__':main()
