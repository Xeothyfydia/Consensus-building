"""Sequential exact-contract governor checks with dated factual office context."""
import argparse
import json
from acquire_simple_verification_sources import fetch
from curate_simple_event_verification import acquired, admit
from verify_simple_governor_context import governor_context
from verify_simple_forecasting_events import BASE, OUT, ROOT, normalize, rows
QUEUE=[('GOVPARTYAZ-26-D','Arizona'),('GOVPARTYCT-26-D','Connecticut'),('GOVPARTYIA-26-D','Iowa')]

def verify_one(ticker,state):
 key='kalshi:'+ticker;original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']==key)
 url='https://api.elections.kalshi.com/trade-api/v2/markets/'+ticker;record=fetch(url,'outcome')
 if not record.get('payload_file'):raise ValueError(record.get('error','Native source unavailable'))
 m=json.loads((ROOT/record['payload_file']).read_text())['market']
 if m.get('ticker')!=ticker or m.get('status')!='finalized' or m.get('result') not in ('yes','no'):raise ValueError('Native identity or resolution mismatch')
 for field in ('rules_primary','rules_secondary'):
  if m.get(field) and normalize(m[field]) not in normalize(original['resolution_criteria']):raise ValueError('Native and frozen rule-version mismatch')
 backgrounds,claims,meta=governor_context(state)
 outcome=acquired(url,[f'"ticker":"{ticker}"','"status":"finalized"',f'"result":"{m["result"]}"',f'"settlement_ts":"{m["settlement_ts"]}"'])
 return admit(key,backgrounds,claims,[outcome],'2026-11-03T00:00:00Z','Exact native ticker matches the frozen public-dataset source ID. Primary and secondary native rules are present in the frozen criteria. Party versus any named-candidate annotation is determined by those rules.',f'The exact native contract is finalized {m["result"].upper()}, settled {m["settlement_ts"]}, with expiration value {m.get("expiration_value")}. The validator independently compares the native binary result with the provider label.','The fixed April 2026 raw wiki revision supplies officeholder, party, start date and applicable term/retirement context before the forecast. This is limited institutional context, not a full campaign account.',limits=['Historical Wikipedia roster is secondary-source background, not a primary-biography audit.','Native market settlement is confirmed; no separate certification of vote counts is claimed.'],context_level='historical_governor_context',label_evidence_kind='native_platform_settlement')

def main():
 p=argparse.ArgumentParser();p.add_argument('--max-events',type=int,default=3);args=p.parse_args()
 if not 1<=args.max_events<=5:raise SystemExit('Choose 1–5 sequential attempts')
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())};n=0
 for ticker,state in QUEUE:
  if 'kalshi:'+ticker in done:continue
  if n>=args.max_events:break
  n+=1
  try:verify_one(ticker,state)
  except (ValueError,KeyError,OSError) as e:print(json.dumps(dict(event_key='kalshi:'+ticker,status='blocked_requires_review',reason=str(e))),flush=True);return
if __name__=='__main__':main()
