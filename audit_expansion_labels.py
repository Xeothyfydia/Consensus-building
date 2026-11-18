"""Separate outcome audit, never forecast input. Public platform APIs only."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

def check(r):
 platform,key=r['platform'],r['event_key'];id=key.split(':',1)[1]
 if platform=='polymarket':url='https://gamma-api.polymarket.com/markets?'+urllib.parse.urlencode({'condition_ids':id})
 elif platform=='kalshi':url='https://api.elections.kalshi.com/trade-api/v2/markets/'+urllib.parse.quote(id)
 elif platform=='manifold':url='https://api.manifold.markets/v0/market/'+urllib.parse.quote(id)
 else:return None
 out={'event_key':key,'url':url,'retrieved_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'forecast_input_forbidden':True,'official_outcome_crosscheck':'pending'}
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Consensus-building public research'}),timeout=25) as f:body=f.read()
  out['response_sha256']=hashlib.sha256(body).hexdigest();obj=json.loads(body)
  # A final result field, not the current trading probability, is required.
  if platform=='polymarket':
   matching=[x for x in obj if x.get('conditionId','').lower()==id.lower()]
   if not matching:raise ValueError('Exact conditionId not returned')
   x=matching[0];names=json.loads(x['outcomes']) if isinstance(x['outcomes'],str) else x['outcomes'];prices=json.loads(x['outcomePrices']) if isinstance(x['outcomePrices'],str) else x['outcomePrices']
   status=x.get('umaResolutionStatus');out.update(platform_question=x.get('question'),closed=x.get('closed'),resolution_status=status,resolution_source=x.get('resolutionSource'),end_date=x.get('endDate'),closed_time=x.get('closedTime'),outcomes=names,outcome_prices=prices)
   final=x.get('closed') is True and status=='resolved' and set(map(float,prices))=={0.,1.}
   if final:out['platform_label']=float(prices[names.index('Yes')])
   out['status']='platform_final_binary_label_observed' if final else 'not_verified_final'
  elif platform=='kalshi':
   x=obj['market']
   if x['ticker']!=id:raise ValueError('Ticker mismatch')
   out.update(platform_question=x.get('title'),platform_status=x.get('status'),result=x.get('result'),close_time=x.get('close_time'),expected_expiration_time=x.get('expected_expiration_time'),rules_primary=x.get('rules_primary'),rules_secondary=x.get('rules_secondary'))
   final=x.get('status') in ['settled','finalized'] and x.get('result') in ['yes','no']
   if final:out['platform_label']=float(x['result']=='yes')
   out['status']='platform_final_binary_label_observed' if final else 'not_verified_final'
  else:
   if x:=obj:
    if x['id']!=id:raise ValueError('Market ID mismatch')
    out.update(platform_question=x.get('question'),is_resolved=x.get('isResolved'),resolution=x.get('resolution'),resolution_time=x.get('resolutionTime'),resolution_probability=x.get('resolutionProbability'))
    final=x.get('isResolved') is True and x.get('resolution') in ['YES','NO']
    if final:out['platform_label']=float(x['resolution']=='YES')
    out['status']='platform_final_binary_label_observed' if final else 'not_verified_final'
 except Exception as e:out.update(status='retrieval_or_validation_failed',error=type(e).__name__,details=str(e)[:200])
 return out

def main():
 rows=list(map(json.loads,(OUT/'independent_event_candidates.jsonl').read_text().splitlines()));rows=[r for r in rows if r['platform']!='metaculus']
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:checks=list(pool.map(check,rows))
 labels={r['event_key']:r for r in map(json.loads,(ROOT/'training_data/outcome_labels_DO_NOT_PROMPT.jsonl').read_text().splitlines())}
 for r in checks:
  saved=labels[r['event_key']];r['forecastbench_provider_label']=saved.get('resolved_to');r['forecastbench_provider_resolution_date']=saved.get('resolution_date');r['forecastbench_label_matches_live_platform']=r.get('platform_label')==saved.get('resolved_to') if 'platform_label' in r else None
 (OUT/'label_audit_DO_NOT_PROMPT.json').write_text(json.dumps({'scope':'Live outcome audit only. Platform settlement is distinct from official event verification. Do not supply to models.','checks':checks},indent=2)+'\n')
 print(json.dumps([{'event_key':r['event_key'],'status':r['status'],'platform_label':r.get('platform_label'),'matches':r['forecastbench_label_matches_live_platform']} for r in checks],indent=2))
if __name__=='__main__':main()
