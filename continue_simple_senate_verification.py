"""Sequential party-outcome Senate reviews; exact IDs and recorded rule versions."""
import argparse
import json
import re
from acquire_simple_verification_sources import fetch
from continue_simple_polymarket_verification import roster, REVISION
from curate_simple_event_verification import acquired, congressional_roster, admit
from verify_simple_forecasting_events import BASE, OUT, ROOT, normalize, rows
PATTERN=r'^Will the (Democrats|Republicans) win the ([A-Za-z ]+) Senate race in 2026\?$'
STATES={'Maine':'ME','Texas':'TX','Iowa':'IA','Alabama':'AL','Ohio':'OH'}
CLARIFIER='The candidates may be named in the contract for the convenience of traders. In the event that any named candidate is replaced as the nominee of their respective party prior to election day, the name in the contract will be updated and the market will resolve based on the replacement nominee of the party.'

def verify_one(original):
 key=original['event_key'];condition=key.split(':',1)[1];match=re.match(PATTERN,original['question'])
 if not match or original['crowd_source']!='polymarket':raise ValueError('Unsupported question')
 target,state_name=match.groups();state=STATES[state_name]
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
 end='2026-11-03' if state=='OH' else '2027-01-03'
 matches=[(p,t) for p in roster() for t in p['terms'] if t['type']=='sen' and t['state']==state and str(t['end'])==end]
 if len(matches)!=1:raise ValueError('Seat/incumbent assignment ambiguous')
 person,term=matches[0];name=person['name']['official_full'];party=term['party']
 quote=f"start: '{term['start']}'\n    end: '{term['end']}'"
 background=congressional_roster([f"bioguide: {person['id']['bioguide']}",f'official_full: {name}',quote,f'state: {state}'],REVISION)
 claims=[dict(text=f'The congressional roster publicly committed on April 22, 2026 lists {name} as a {party} U.S. senator for {state_name}, with the recorded service period {term["start"]} to {term["end"]}. This identifies the seat’s prior officeholder and party before the forecast. It does not establish that the officeholder was running for another term.',source_ids=[background['source_id']]),dict(text='The question predicts the party winning the 2026 Senate election, including any runoff, rather than the incumbent’s future tenure. The original settlement rules distinguish a party nominee from an independent candidate. Prior party control is context, not a win probability. No candidate replacement, primary result, state polling or later campaign development is inferred from the roster.',source_ids=[background['source_id']])]
 if state=='OH':
  background['support_quotes'].append('how: appointment')
  claims.append(dict(text='The roster explicitly marks this Senate service as an appointment and records an end date of November 3, 2026. Appointment to the seat is not a prior electoral victory in this contest; the pending election outcome remains the forecast target.',source_ids=[background['source_id']]))
 outcome=acquired(url,[condition,'"closed":true','"umaResolutionStatus":"resolved"',json.dumps(market['outcomePrices'])])
 return admit(key,[background],claims,[outcome],'2026-11-03T00:00:00Z',f'Exact condition ID and party-outcome question match. {note}',f'The exact native market is closed, UMA-resolved and has a terminal binary settlement vector identifying {winner} as the winning outcome. The validator separately compares that value with the dataset label.','The dated roster supplies minimal state/seat/officeholder/party context, while the full frozen criteria define the party nomination and resolution conditions. This is a limited crowd-conditioned calibration example, not a full campaign dossier.',limits=['Native-platform settlement verification, not an independent certification audit.','Minimal historical incumbency context; no polling or full candidate narrative.'],context_level=('appointment_context' if state=='OH' else 'minimal_incumbency_context'),label_evidence_kind='native_platform_settlement')

def main():
 p=argparse.ArgumentParser();p.add_argument('--max-events',type=int,default=7);args=p.parse_args()
 if not 1<=args.max_events<=10:raise SystemExit('Choose 1–10 sequential attempts')
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())}
 queue=[r for r in rows(BASE/'event_inputs.jsonl') if r['event_key'] not in done and r['crowd_source']=='polymarket' and re.match(PATTERN,r['question'])]
 path=OUT/'sequential_senate_progress_DO_NOT_PROMPT.json';log=json.loads(path.read_text()) if path.exists() else []
 for r in queue[:args.max_events]:
  entry=dict(event_key=r['event_key'])
  try:verify_one(r);entry['status']='verified_training_ready'
  except (ValueError,KeyError,OSError) as e:
   entry.update(status='blocked_requires_review',reason=str(e));log.append(entry);path.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(entry),flush=True);return
  log.append(entry);path.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(entry),flush=True)
if __name__=='__main__':main()
