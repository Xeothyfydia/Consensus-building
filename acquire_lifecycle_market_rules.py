"""Recover current primary-market rules as audit leads, never historical prompt evidence."""
import concurrent.futures,datetime as dt,hashlib,json,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3';CACHE=ROOT/'work/lifecycle_v3/market_rules'
def get(event):
 condition=event['event_key'].split(':',1)[1];url='https://clob.polymarket.com/markets/'+condition;r=dict(event_key=event['event_key'],question=event['question'],request_url=url,retrieved_at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),forecast_input_forbidden=True,status='not_retrieved')
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'ConsensusBuildingResearch/0.1'})
  with urllib.request.urlopen(req,timeout=20) as response:body=response.read(2*1024*1024+1)
  if len(body)>2*1024*1024:raise ValueError('Response too large')
  data=json.loads(body)
  if data.get('condition_id')!=condition:raise ValueError('Condition ID mismatch')
  sha=hashlib.sha256(body).hexdigest();target=CACHE/(sha+'.json');target.write_bytes(body)
  r.update(status='current_rules_recovered_historical_version_not_verified',payload_file=str(target.relative_to(ROOT)),payload_sha256=sha,market_question=data.get('question'),description=data.get('description'),market_slug=data.get('market_slug'))
 except Exception as exc:r.update(status='retrieval_failed',error=type(exc).__name__)
 return r
if __name__=='__main__':
 CACHE.mkdir(exist_ok=True,parents=True);events=[json.loads(s) for s in (OUT/'active_questions_REVIEW_ONLY.jsonl').read_text().splitlines()];missing=[e for e in events if e['branch']=='expansion' and e['resolution_criteria'].strip().lower()=='n/a' and e['event_key'].startswith('polymarket:')]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(get,missing))
 (OUT/'market_rules_recovery_DO_NOT_PROMPT.json').write_text(json.dumps(records,indent=2)+'\n')
 for r in records:print(r['event_key'],r['status'])
