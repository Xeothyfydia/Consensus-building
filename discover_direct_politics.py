"""Direct platform expansion beyond the ForecastBench inventory. Outcome audit only.
Select by topic and date, never yes/no value. No model inputs are exported.
"""
import concurrent.futures
import datetime as dt
import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'
SERIES={'KXCARNEYOUT':'canada-federal-government','KXLECORNUANNOUNCEOUT':'france-government','KXBOLOJANOUT':'romania-government','KXESPMLEAVE':'spain-government','KXSULYOKOUT':'hungary-presidency','KXJAPANFOODTAX':'japan-food-tax','KXAUSEUFTA':'australia-eu-trade','KXPOLANDABORTION':'poland-abortion-law','KXITALYEXITTAX':'italy-exit-tax','KXMEXMINWAGE':'mexico-minimum-wage','KXGERMANYCONFIDENCE':'germany-federal-government','KXGOVFALLJAPAN':'japan-government','KXSNAPUK':'uk-leadership2026','KXCANSNAP':'canada-federal-government','KXFRANCEEMERGENCY':'france-emergency-policy'}

def fetch_series(pair):
 ticker,family=pair
 url='https://api.elections.kalshi.com/trade-api/v2/markets?'+urllib.parse.urlencode({'series_ticker':ticker,'status':'settled','limit':200})
 record={'series':ticker,'family':family,'url':url,'retrieved_at_utc':dt.datetime.now(dt.timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(url,timeout=25) as f:body=f.read()
  obj=json.loads(body);record.update(status='retrieved',response_sha256=hashlib.sha256(body).hexdigest(),cursor=obj.get('cursor'),markets=obj.get('markets',[]))
 except Exception as e:record.update(status='failed',error=type(e).__name__,details=str(e)[:160])
 return record

def main():
 OUT.mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:audits=list(pool.map(fetch_series,SERIES.items()))
 inventory={r['event_key'] for r in map(json.loads,(ROOT/'training_data/event_inventory.jsonl').read_text().splitlines())}
 candidates=[]
 for a in audits:
  for m in a.get('markets',[]):
   key='kalshi:'+m['ticker'];closed=m.get('close_time','')
   if key in inventory or m.get('status') not in ['settled','finalized'] or m.get('result') not in ['yes','no']:continue
   if not ('2026-05-01' <= closed[:10] <= '2026-11-18'):continue
   candidates.append({'event_key':key,'platform':'kalshi','question':m.get('title'),'family':a['family'],'close_time_NOT_first_public_signal':closed,'open_time':m.get('open_time'),'platform_label':float(m['result']=='yes'),'platform_status':m['status'],'rules_primary':m.get('rules_primary'),'rules_secondary':m.get('rules_secondary'),'event_ticker':m.get('event_ticker'),'api_url':'https://api.elections.kalshi.com/trade-api/v2/markets/'+urllib.parse.quote(m['ticker']),'source':'Direct public platform API; not in existing 922-event ForecastBench inventory','official_outcome_crosscheck':'pending','historical_consensus':'not_retrieved','archived_evidence':'not_retrieved','forecast_input_forbidden':True,'generation_allowed':False,'evaluation_ready':False})
 candidates.sort(key=lambda r:(r['close_time_NOT_first_public_signal'],r['event_key']),reverse=True)
 # One recent representative per family, independent of label value.
 seen=set();selected=[]
 for r in candidates:
  if r['family'] not in seen:seen.add(r['family']);selected.append(r)
 report={'scope':'Direct resolved-platform discovery and outcome audit; NOT forecast input.','queried_series':len(audits),'eligible_contracts':len(candidates),'selected_family_representatives':len(selected),'selection':'Newest closing date per proposed family among final binary 2026-05-01 through 2026-11-18 contracts, excluding existing inventory; result value does not rank selection.','pagination_warning':'Only first 200 settled contracts per series; cursor retained, not exhaustive.','candidates':selected,'all_eligible':candidates,'requests':audits}
 (OUT/'direct_platform_candidates_DO_NOT_PROMPT.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({'series':len(audits),'eligible':len(candidates),'representatives':[{k:r[k] for k in ['event_key','question','family','close_time_NOT_first_public_signal','platform_label']} for r in selected]},indent=2))
if __name__=='__main__':main()
