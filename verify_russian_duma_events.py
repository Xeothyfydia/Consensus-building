"""Sequential Duma reviews; seat totals and pre-election seat gains stay distinct."""
import json
from verify_diverse_elections import historical,exact_native
from verify_simple_forecasting_events import BASE,OUT,rows
from curate_simple_event_verification import admit
TARGETS={
 'Will New People (NL) win the second-most seats in the next Russian parliamentary election?':'second',
 'Will United Russia (ER) gain the most seats in the next Russian parliamentary election?':'gain',
 'Will United Russia (ER) win the most seats in the next Russian parliamentary election?':'most',
 'Will the Liberal Democratic Party of Russia (LDPR) gain the most seats in the next Russian parliamentary election?':'gain',
 'Will New People (NL) gain the most seats in the next Russian parliamentary election?':'gain',
 'Will the Liberal Democratic Party of Russia (LDPR) win the second-most seats in the next Russian parliamentary election?':'second',
 'Will United Russia (ER) win the third-most seats in the next Russian parliamentary election?':'third',
 'Will United Russia (ER) win the second-most seats in the next Russian parliamentary election?':'second',
 'Will the Communist Party of the Russian Federation (KPRF) gain the most seats in the next Russian parliamentary election?':'gain',
 'Will New People (NL) win the most seats in the next Russian parliamentary election?':'most',
}

def verify_one(original):
 role=TARGETS[original['question']];criteria=original['resolution_criteria']
 if role=='gain':
  if 'compared to before the election' not in criteria or 'number of seats gained' not in criteria:raise ValueError('Gain baseline requires new review')
  target='The target is greatest net seat gain compared with the composition before the election, not the largest resulting seat total. The earlier 2021 result and a June snapshot must not be substituted for the actual pre-election baseline. The frozen valid-vote and abbreviation tie-breakers remain controlling.'
 elif role in ('second','third'):
  if f'{role} greatest number of seats' not in criteria or not any(x in criteria for x in (f'{role} finishing position',f'{role}-highest finishing position')):raise ValueError('Rank criteria require new review')
  target=f'The target is exactly {role} place by total State Duma seats won, not seat gains or participation in government. The frozen ranking uses valid votes then listed abbreviations to break a seat tie, and preserves the coalition clauses.'
 else:
  if 'greatest number of seats' not in criteria or 'number of seats won' not in criteria:raise ValueError('Plurality criteria require new review')
  target='The target is the greatest resulting State Duma seat total, not the greatest increase in seats, popular-vote percentage alone, or government participation. The frozen tie and coalition provisions remain controlling.'
 a,text=historical('2026 Russian legislative election','2026-06-21T00:05:23+00:00')
 a['support_quotes']=['| election_date = 20 September 2026','| seats_for_election = All 450 seats to the [[State Duma]]','| party1 = United Russia','| last_election1 = 324 seats, 49.82%','| party2 = Communist Party of the Russian Federation','| last_election2 = 57 seats, 18.93%','| party3 = Liberal Democratic Party of Russia','| last_election3 = 21 seats, 7.55%','| party4 = A Just Russia','| last_election4 = 27 seats, 7.46%','| party5 = New People (political party)','| last_election5 = 13 seats, 5.32%','| seats_before1 = 315','Half of the seats (225) are elected by [[party-list proportional representation]] with a 5% [[electoral threshold]]','The other half elected in 225 [[Constituencies of Russia|single-member constituencies]]']
 claims=[dict(text='The pinned pre-forecast June overview scheduled Russia’s State Duma election for September 20, 2026 for all 450 seats. It described a parallel system: 225 party-list proportional seats with a 5% threshold and 225 single-member constituencies. A national party-list vote share is therefore not itself a total-seat forecast.',source_ids=[a['source_id']]),dict(text='The overview recorded 2021 election seat totals of United Russia 324, KPRF 57, LDPR 21, A Just Russia 27 and New People 13. It separately recorded United Russia with 315 seats in its pre-election-composition field. Those are different historical measures: the June page is not a certified September baseline, and no later seat change or defection is inferred from it.',source_ids=[a['source_id']]),dict(text=target,source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[outcome],'2026-09-20T00:00:00Z','The exact condition, question and full frozen native criteria match. '+target,f'The exact native contract is closed and UMA-resolved with settlement vector {m["outcomePrices"]}, matching the provider label.','Pinned pre-forecast electoral-system and party/seat history establishes the relevant quantities while separating prior-election totals, historical composition, seat gains and final seat rank.',limits=['Historical institutional/party context rather than a full campaign, polling or election-integrity assessment.','Native contract settlement verified, not an independent official count or recomputation of seat gains.','All related Russian national-election contracts remain in their conservative existing family and split.'],context_level='historical_duma_system_and_seat_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())}
 for original in rows(BASE/'event_inputs.jsonl'):
  if original['question'] in TARGETS and original['event_key'] not in done:verify_one(original)
