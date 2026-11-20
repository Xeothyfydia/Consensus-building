"""Sequential explicitly selected governor/primary candidate contract reviews."""
import argparse
import json
from acquire_simple_verification_sources import fetch
from continue_simple_polymarket_verification import REVISION
from curate_simple_event_verification import acquired, congressional_roster, admit
from verify_simple_governor_context import governor_context
from verify_simple_forecasting_events import BASE, OUT, ROOT, normalize, rows, stamp
QUEUE=[('0x521d35b8e294b0e0560063a9ed113cef947281fc4d3fea796f1bfb517e68b795','Arizona','Andy Biggs'),('0xa5d79e71e66c9fe122f8b8b3ca6ab7a0e3048bd8508f130746944e92ed79ddf3','California','Xavier Becerra'),('0xafda84d1726c745016d74267018b34884919eb989a399a46bdd3a4968e4a6f4f','Minnesota','Amy Klobuchar'),('0xb120cb1c26ad4568844f8e7ee7a91487d5cf4d246fd40410c1f3d4061bfd3587','Alaska','Tom Begich'),('0x9aba5bf074182d803c1b6a10814497875562ebb1c62483b36d2a305fc49e0792','Alaska','Bernadette Wilson')]

def role_context(name):
 if name=='Xavier Becerra':
  source=congressional_roster(['official_full: Xavier Becerra',"start: '2017-01-03'\n    end: '2017-01-24'\n    state: CA\n    district: 34\n    party: Democrat"],REVISION,filename='legislators-historical.yaml')
  claim='The historical congressional roster records Xavier Becerra as a Democratic U.S. representative from California, with his final recorded House service ending January 24, 2017. This is prior public-office experience, not evidence of winning the later governor election.'
 elif name=='Amy Klobuchar':
  source=congressional_roster(['official_full: Amy Klobuchar',"start: '2025-01-03'\n    end: '2031-01-03'\n    state: MN"],REVISION)
  claim='The public congressional roster records Amy Klobuchar as a Democratic U.S. senator from Minnesota, including a term beginning January 3, 2025 and ending January 3, 2031. Senate service is distinct from winning a governor primary; no later primary result is inferred from the roster.'
 elif name=='Andy Biggs':
  source=congressional_roster(['official_full: Andy Biggs',"start: '2025-01-03'\n    end: '2027-01-03'\n    state: AZ\n    district: 5\n    party: Republican"],REVISION)
  claim='The dated public congressional roster lists Andy Biggs as a Republican House member for Arizona’s 5th District in the 2025–2027 term. This identifies prior office and party, not a result of a subsequent governor primary.'
 else:return [],[]
 return [source],[dict(text=claim,source_ids=[source['source_id']])]

def verify_one(condition,state,name):
 key='polymarket:'+condition;original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']==key)
 url=f'https://gamma-api.polymarket.com/markets?condition_ids={condition}&closed=true';record=fetch(url,'outcome')
 if not record.get('payload_file'):raise ValueError(record.get('error','Native source unavailable'))
 ms=[m for m in json.loads((ROOT/record['payload_file']).read_text()) if m.get('conditionId')==condition]
 if len(ms)!=1:raise ValueError('Exact condition absent or ambiguous')
 m=ms[0]
 if normalize(m['question'])!=normalize(original['question']) or normalize(m['description'])!=normalize(original['resolution_criteria']):raise ValueError('Named candidate question/rules differ from frozen record')
 if m.get('closed') is not True or m.get('umaResolutionStatus')!='resolved':raise ValueError('Native market not explicitly resolved')
 outcomes=json.loads(m['outcomes']);prices=list(map(float,json.loads(m['outcomePrices'])))
 if set(outcomes)!={'Yes','No'} or sorted(prices)!=[0.0,1.0]:raise ValueError('No binary terminal settlement')
 winner=outcomes[prices.index(1.0)]
 backgrounds,claims,meta=governor_context(state);extra,extra_claims=role_context(name);backgrounds+=extra;claims+=extra_claims
 is_primary='primary' in original['question'].lower()
 claims.append(dict(text=('This question concerns a party primary nomination, not the November general-election winner. The supplied settlement criteria keep the primary, candidate and party target explicit.' if is_primary else 'This question concerns the named candidate winning the general election for governor, not merely winning a nomination or the candidate’s party retaining office. The supplied settlement criteria keep that candidate-specific target explicit.'),source_ids=[backgrounds[0]['source_id']]))
 proof=acquired(url,[condition,'"closed":true','"umaResolutionStatus":"resolved"',json.dumps(m['outcomePrices'])])
 audit=next(r for r in rows(BASE/'provenance_and_labels_DO_NOT_PROMPT.jsonl') if r['event_key']==key)
 stop=min(stamp(audit['provider_resolution_date']),stamp(m['closedTime']).replace(hour=0,minute=0,second=0,microsecond=0),stamp('2026-11-03T00:00:00Z')).isoformat()
 return admit(key,backgrounds,claims,[proof],stop,'Exact condition ID, named-candidate question wording and complete frozen/native settlement descriptions match. Primary and general-election targets are not interchanged.',f'The exact native contract is closed and UMA-resolved, with a terminal Yes/No vector identifying {winner}. Native result, provider label and temporal ordering are checked separately.','The pre-forecast raw governor revision supplies relevant incumbent/party/term-limit context. Where available, a pinned congressional record adds the named candidate’s prior office. This remains limited institutional context, not a complete campaign or polling dossier.',limits=['Historical roster background includes a secondary Wikipedia source; no primary-biography audit is claimed.','Native contract settlement is verified, not a separate official vote-count audit.'],context_level='candidate_and_governor_context' if extra else 'historical_governor_context',label_evidence_kind='native_platform_settlement')

def main():
 p=argparse.ArgumentParser();p.add_argument('--max-events',type=int,default=5);args=p.parse_args()
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())};count=0
 for condition,state,name in QUEUE:
  if 'polymarket:'+condition in done:continue
  if count>=args.max_events:break
  count+=1
  try:verify_one(condition,state,name)
  except (ValueError,KeyError,OSError) as e:print(json.dumps(dict(event_key='polymarket:'+condition,status='blocked_requires_review',reason=str(e))),flush=True);return
if __name__=='__main__':main()
