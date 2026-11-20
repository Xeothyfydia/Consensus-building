"""Sequential, bounded review of explicit House contracts with missing background.

Each event is fetched, checked and released before the next begins. Stop on a
mismatch, unavailable evidence or a failed audit; never auto-approve unknown types.
"""
import argparse
import json
from acquire_simple_verification_sources import fetch
from curate_simple_event_verification import reviewed_house_race
from verify_simple_forecasting_events import OUT
QUEUE=[('KXHOUSERACE-SC07-26-R','SC',7),('KXHOUSERACE-CO05-26-R','CO',5),('HOUSEMI7-26-D','MI',7),('HOUSENC1-26-D','NC',1),('HOUSEVA2-26-D','VA',2),('KXHOUSEMO5-26-R','MO',5),('KXHOUSERACE-MD01-26-R','MD',1),('KXHOUSERACE-GA02-26-D','GA',2),('KXHOUSERACE-VA05-26-R','VA',5),('KXHOUSETX9-26-D','TX',9)]

def main():
 p=argparse.ArgumentParser();p.add_argument('--max-events',type=int,default=5);args=p.parse_args()
 if not 1<=args.max_events<=20:raise SystemExit('Choose 1–20 event attempts per run')
 reviews=json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text());done={r['event_key'] for r in reviews};count=0
 log_path=OUT/'sequential_house_progress_DO_NOT_PROMPT.json';log=json.loads(log_path.read_text()) if log_path.exists() else []
 for ticker,state,district in QUEUE:
  if 'kalshi:'+ticker in done:continue
  if count>=args.max_events:break
  count+=1;record=dict(event_key='kalshi:'+ticker)
  try:
   source=fetch(f'https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}','outcome')
   if source['status']!='retrieved_pending_body_review':raise ValueError(source.get('error','Source retrieval failed'))
   reviewed_house_race(ticker,state,district)
   record['status']='verified_training_ready'
  except (ValueError,KeyError,OSError) as e:
   record.update(status='blocked_requires_review',reason=str(e));log.append(record);log_path.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(record),flush=True);return
  log.append(record);log_path.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(record),flush=True)
 print('Sequential events completed this run:',count,flush=True)
if __name__=='__main__':main()
