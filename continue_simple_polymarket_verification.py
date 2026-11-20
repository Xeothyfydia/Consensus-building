"""Sequential exact-target House checks using Gamma's explicit resolved status.

Terminal prices alone never qualify. Checks exact condition ID, question, frozen
rules, UMA resolved flag, closed flag and binary settlement vector before release.
"""
import argparse
import functools
import json
import re
import yaml
from acquire_simple_verification_sources import fetch
from curate_simple_event_verification import acquired, congressional_roster, admit
from verify_simple_forecasting_events import BASE, OUT, ROOT, normalize, rows
REVISION='a9ee69e4d2e6a59547e019c78290d3ec07d9ddac'
PATTERN=r'^Will the (Democratic|Republican) Party win the ([A-Z]{2})-(\d+) House seat\?$'

@functools.lru_cache(maxsize=1)
def roster():
 records=json.loads((OUT/'acquisitions_DO_NOT_PROMPT.json').read_text())
 record=next(r for r in records if REVISION+'/legislators-current.yaml' in r['source_url'])
 return yaml.safe_load((ROOT/record['payload_file']).read_text())

def california_background():
 a=acquired('https://vig.cdn.sos.ca.gov/2025/special/pdf/complete-vig.pdf',['17th day of September, 2025','starting in 2026','2030'])
 a.update(availability_kind='versioned_public_document',document_identity='California 2025 statewide special-election official voter guide',publication_date_quote='17th day of September, 2025',available_at_utc='2025-11-05T00:00:00Z',availability_explanation='Official voter guide certified September 17 for distribution before the November 4, 2025 election; fixed 2025 document edition.')
 b=acquired('https://elections.cdn.sos.ca.gov/sov/2025-special/sov/complete-sov.pdf',['12 day of December, 2025','The following proposed law was approved by voters','7,453,339','64.4%'])
 b.update(availability_kind='versioned_public_document',document_identity='California November 4, 2025 statewide special-election certified Statement of Vote',publication_date_quote='12 day of December, 2025',available_at_utc='2026-01-01T00:00:00Z',availability_explanation='Fixed official 2025 election report with December 12, 2025 certification and matching 2025 PDF creation metadata; conservative beginning-of-2026 availability bound, not a claimed exact posting hour.')
 claims=[dict(text='California’s official 2025 special-election voter guide described Proposition 50 as authorizing temporary congressional district maps starting with the 2026 elections and continuing through the 2030 cycle, after which the independent commission would resume drawing maps. This is structural context for a 2026 district-party forecast: the district number should not automatically be assumed to describe the same geography or incumbent as in the prior election.',source_ids=[a['source_id']]),dict(text='The Secretary of State’s certified statement for the November 4, 2025 special election records Proposition 50 as approved with 7,453,339 Yes votes, or 64.4%. This prior-year result was known before the 2026 forecast. It establishes the map-change context, not the winner of any 2026 House race. No old-district incumbent, constituency polling or candidate advantage is inferred for the redrawn district.',source_ids=[b['source_id']])]
 return [a,b],claims

def texas23_background():
 a=congressional_roster(['official_full: Tony Gonzales',"start: '2025-01-03'\n    end: '2026-04-14'\n    state: TX\n    district: 23\n    party: Republican"],REVISION,filename='legislators-historical.yaml')
 claims=[dict(text='The congressional historical roster committed on April 22, 2026 records Republican Tony Gonzales as having represented Texas’s 23rd District from January 2021, with his final recorded term ending April 14, 2026. This pre-forecast record does not support treating him as a continuing incumbent in the subsequent general-election contest.',source_ids=[a['source_id']]),dict(text='The question concerns the party winning the district’s 2026 House election. The prior representative’s party and recorded early term end provide institutional context, not a prediction of the next winner. No replacement member, primary-election outcome, candidate endorsement, district polling or reason for the early term end is inferred from this roster.',source_ids=[a['source_id']])]
 return [a],claims

def verify_one(original):
 key=original['event_key'];condition=key.split(':',1)[1]
 match=re.match(PATTERN,original['question'])
 if original['crowd_source']!='polymarket' or not match:raise ValueError('Unsupported question type')
 target_party,state,district=match.groups();district=int(district)
 url=f'https://gamma-api.polymarket.com/markets?condition_ids={condition}&closed=true'
 record=fetch(url,'outcome')
 if not record.get('payload_file'):raise ValueError(record.get('error','Native source unavailable'))
 result=json.loads((ROOT/record['payload_file']).read_text())
 markets=[m for m in result if m.get('conditionId')==condition]
 if len(markets)!=1:raise ValueError('Exact condition ID not returned uniquely')
 market=markets[0]
 if normalize(market['question'])!=normalize(original['question']):raise ValueError('Native question wording differs')
 erratum=None
 if normalize(market['description'])!=normalize(original['resolution_criteria']):
  old='The midterm elections will take place on November 4, 2026.'
  new='The midterm elections will take place on November 3, 2026.'
  corrected=original['resolution_criteria'].replace(old,new)
  if old not in original['resolution_criteria'] or normalize(market['description'])!=normalize(corrected):raise ValueError('Native settlement rules differ beyond the reviewed election-date typo')
  legal=acquired('https://www.govinfo.gov/content/pkg/USCODE-2024-title2/pdf/USCODE-2024-title2-chap1-sec7.pdf',['§ 7. Time of election','The Tuesday next after the 1st Monday in No-','Representatives and Delegates to the Congress'])
  erratum=dict(kind='us_house_2026_calendar_typo',corrected_resolution_criteria=corrected,supporting_sources=[legal],explanation='The named event remains the same 2026 congressional election. Only the incorrect descriptive calendar sentence changes. The statutory Tuesday-after-first-Monday rule yields November 3 in 2026, independently of election outcomes. Frozen original wording remains in the candidate inventory.')
 if market.get('closed') is not True or market.get('umaResolutionStatus')!='resolved':raise ValueError('No explicit final native resolution status')
 outcomes=json.loads(market['outcomes']);prices=list(map(float,json.loads(market['outcomePrices'])))
 if set(outcomes)!={'Yes','No'} or sorted(prices)!=[0.0,1.0]:raise ValueError('No unambiguous binary settlement vector')
 winner=outcomes[prices.index(1.0)]
 if state=='CA':
  background_sources,claims=california_background()
 elif state=='TX' and district==23:
  background_sources,claims=texas23_background()
 else:
  candidates=[(p,t) for p in roster() for t in p['terms'] if t['type']=='rep' and t['state']==state and t.get('district')==district and '2025-01-03'<=str(t['start'])<='2026-04-22' and str(t['end'])=='2027-01-03']
  if len(candidates)!=1:raise ValueError('Historical district incumbent unavailable or ambiguous')
  person,term=candidates[0];name=person['name']['official_full'];party=term['party']
  quote=f"start: '{term['start']}'\n    end: '2027-01-03'\n    state: {state}\n    district: {district}\n    party: {party}"
  source=congressional_roster([f'official_full: {name}',quote],REVISION)
  claims=[dict(text=f'The congressional roster publicly committed on April 22, 2026 lists {name} as a {party} representative for {state}-{district:02d}. It records this House service period as {term['start']} to {term['end']}. This is dated incumbent/party/district context that was publicly available before this forecast.',source_ids=[source['source_id']]),dict(text=f'The market asks whether the {target_party} Party wins the district’s 2026 House election. The roster describes the prior incumbent term, not the next election’s outcome. Incumbency is not a numerical win probability; no constituency polling, opposition-candidate strength or later campaign information is inferred. The exact election/party-affiliation rules remain in the supplied resolution criteria.',source_ids=[source['source_id']])]
  background_sources=[source]
 support=[condition,'"closed":true','"umaResolutionStatus":"resolved"',json.dumps(market['outcomePrices'])]
 outcome=acquired(url,support)
 return admit(key,background_sources,claims,[outcome],'2026-11-03T00:00:00Z',f'The exact Polymarket condition ID, question wording and substantive settlement description match the frozen ForecastBench record; any independently checked calendar typo is explicitly retained as an erratum for {state}-{district:02d}.',f'The native market is closed and explicitly UMA-resolved. Its terminal Yes/No settlement vector identifies {winner} as the winning outcome. This is used only together with resolved status, not inferred from a live market price.',('Official prior-year election documents supply material 2026 redistricting context without incorrectly transferring an old district incumbent.' if state=='CA' else 'The pre-forecast historical roster documents the prior representative’s early term end without inventing a continuing incumbent.' if state=='TX' and district==23 else 'The dated public roster provides sufficient minimal incumbent/party/district/term context for a simplified crowd-conditioned calibration example, replacing rules-only background.'),limits=['Native-platform resolution confirmed; this is not an independent official vote-count audit.','Background is limited to dated institutional/structural facts; no constituency polling or complete campaign narrative is included.'],context_level=('structural_election_context' if state=='CA' else 'recent_vacancy_context' if state=='TX' and district==23 else 'minimal_incumbency_context'),label_evidence_kind='native_platform_settlement',criteria_erratum=erratum)

def main():
 p=argparse.ArgumentParser();p.add_argument('--max-events',type=int,default=10);args=p.parse_args()
 if not 1<=args.max_events<=60:raise SystemExit('Choose 1–60 sequential attempts')
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())}
 queue=[r for r in rows(BASE/'event_inputs.jsonl') if r['event_key'] not in done and r['crowd_source']=='polymarket' and re.match(PATTERN,r['question'])]
 logpath=OUT/'sequential_polymarket_progress_DO_NOT_PROMPT.json';log=json.loads(logpath.read_text()) if logpath.exists() else []
 for original in queue[:args.max_events]:
  entry=dict(event_key=original['event_key'])
  try:
   verify_one(original);entry['status']='verified_training_ready'
  except (ValueError,KeyError,OSError) as e:
   entry.update(status='blocked_requires_review',reason=str(e));log.append(entry);logpath.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(entry),flush=True);return
  log.append(entry);logpath.write_text(json.dumps(log,indent=2)+'\n');print(json.dumps(entry),flush=True)
if __name__=='__main__':main()
