"""Sequential party-outcome governor reviews with dated historical roster context."""
import argparse
import json
import re
from acquire_simple_verification_sources import fetch
from verify_simple_governor_context import governor_context
from curate_simple_event_verification import acquired, congressional_roster, admit
from verify_simple_forecasting_events import BASE, OUT, ROOT, normalize, rows
PATTERN=r'^Will the (Democrats|Republicans) win the ([A-Za-z ]+) governor race in 2026\?$'
CLARIFIER='The candidates may be named in the contract for the convenience of traders. In the event that any named candidate is replaced as the nominee of their respective party prior to election day, the name in the contract will be updated and the market will resolve based on the replacement nominee of the party.'

def verify_one(original):
 key=original['event_key'];condition=key.split(':',1)[1];match=re.match(PATTERN,original['question'])
 if not match or original['crowd_source']!='polymarket':raise ValueError('Unsupported question')
 target,state_name=match.groups()
 url=f'https://gamma-api.polymarket.com/markets?condition_ids={condition}&closed=true'
 source=fetch(url,'outcome')
 if not source.get('payload_file'):raise ValueError(source.get('error','Native source unavailable'))
 ms=[m for m in json.loads((ROOT/source['payload_file']).read_text()) if m.get('conditionId')==condition]
 if len(ms)!=1:raise ValueError('Exact condition absent or ambiguous')
 market=ms[0]
 if normalize(market['question'])!=normalize(original['question']):raise ValueError('Question mismatch')
 note='Exact frozen and native settlement descriptions match.'
 if normalize(market['description'])!=normalize(original['resolution_criteria']):
  if CLARIFIER not in market['description'] or normalize(market['description'].replace(CLARIFIER,''))!=normalize(original['resolution_criteria']):raise ValueError('Unreviewed rule-version difference')
  note='The native version adds an explicit replacement-nominee clarification. The frozen question is a generic party-outcome question and already defines party representation through the nominee, not a named candidate. Independent-candidate exclusion and the three-media-source/certification rule are unchanged. No input rule has been silently rewritten.'
 if market.get('closed') is not True or market.get('umaResolutionStatus')!='resolved':raise ValueError('Native market not explicitly resolved')
 outcomes=json.loads(market['outcomes']);prices=list(map(float,json.loads(market['outcomePrices'])))
 if set(outcomes)!={'Yes','No'} or sorted(prices)!=[0.0,1.0]:raise ValueError('No unambiguous binary settlement')
 winner=outcomes[prices.index(1.0)]
 background_sources,claims,meta=governor_context(state_name)
 outcome=acquired(url,[condition,'"closed":true','"umaResolutionStatus":"resolved"',json.dumps(market['outcomePrices'])])
 return admit(key,background_sources,claims,[outcome],'2026-11-03T00:00:00Z',f'Exact condition ID and party-outcome question match. {note}',f'The exact native market is closed, UMA-resolved and has a terminal binary settlement vector identifying {winner} as the winning outcome. The validator separately compares that value with the dataset label.','The raw historical revision supplies governor identity, party, start date and any explicit term-limit/retirement flag before the forecast. It is secondary-source institutional context, not a complete campaign dossier.',limits=['Native-platform settlement verification, not an independent certification audit.','Background comes from a dated historical Wikipedia roster, not an independently audited primary biography; no polling or full candidate narrative is claimed.'],context_level='historical_governor_context',label_evidence_kind='native_platform_settlement')

def main():
 p=argparse.ArgumentParser();p.add_argument('--max-events',type=int,default=10);args=p.parse_args()
 if not 1<=args.max_events<=20:raise SystemExit('Choose 1–20 sequential attempts')
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())}
 queue=[r for r in rows(BASE/'event_inputs.jsonl') if r['event_key'] not in done and r['crowd_source']=='polymarket' and re.match(PATTERN,r['question'])]
 path=OUT/'sequential_governor_progress_DO_NOT_PROMPT.json';log=json.loads(path.read_text()) if path.exists() else []
 for r in queue[:args.max_events]:
  entry=dict(event_key=r['event_key'])
  try:verify_one(r);entry['status']='verified_training_ready'
  except (ValueError,KeyError,OSError) as e:
   entry.update(status='blocked_requires_review',reason=str(e));log.append(entry);path.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(entry),flush=True);return
  log.append(entry);path.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(entry),flush=True)
if __name__=='__main__':main()
