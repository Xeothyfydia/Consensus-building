"""Review fixed-date Fed releases and exact native contracts, one event at a time."""
from curate_diverse_event_verification import dated_document
from curate_simple_event_verification import acquired,admit
from verify_diverse_elections import exact_native
from verify_simple_forecasting_events import BASE,rows,check_source
APRIL='https://www.federalreserve.gov/newsevents/pressreleases/monetary20260429a.htm'
JUNE='https://www.federalreserve.gov/newsevents/pressreleases/monetary20260617a.htm'

def june_event(phrase):
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if phrase in r['question'])
 a=dated_document(APRIL,['April 29, 2026','maintain the target range for the federal funds rate at 3‑1/2 to 3‑3/4 percent','Inflation is elevated','Job gains have remained low','Developments in the Middle East'],'April 29, 2026','2026-04-30T00:00:00Z','Fed fixed April 29, 2026 FOMC release monetary20260429a')
 check_source(a,original['forecast_as_of_utc'])
 claims=[dict(text='The April 29, 2026 FOMC statement maintained the federal-funds target range at 3.50–3.75%. It described solid economic expansion, low average job gains, a little-changed unemployment rate and elevated inflation partly reflecting global energy prices. It also described Middle East developments as a source of uncertainty. These are pre-May-10 policy conditions, not the June decision.',source_ids=[a['source_id']]),dict(text='The statement retained an assessment of incoming data, outlook and risks before further policy adjustments. This market measures the change in the upper bound of the target range at the June 16–17 meeting, rather than the effective funds rate or a different administered rate. Its frozen rules retain the 25bp rounding convention and missing-statement fallback. A held target upper bound is a zero change, distinct from a 25bp increase.',source_ids=[a['source_id']])]
 official=acquired(JUNE,['June 17, 2026','maintain the target range for the federal funds rate at 3-1/2 to 3-3/4 percent'])
 native,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[official,native],'2026-06-17T00:00:00Z','The exact native question and full frozen rules match the June meeting upper-bound change target. The official statement directly says the target was maintained, avoiding substitution of another interest rate.',f'The June 17 FOMC statement explicitly maintained the 3.50–3.75% range. The exact resolved contract has vector {m["outcomePrices"]}, agreeing with both that unchanged decision and the dataset label.','A fixed dated pre-forecast FOMC release establishes prior range, economic/inflation conditions and conditional policy framework.',limits=['Version-specific official releases with publication lines are used; these are not contemporaneous archive captures of current HTML navigation.','Original crowd observation age is preserved.'],context_level='primary_policy_and_macro_context',label_evidence_kind='primary_document_and_native_settlement')

def later_meeting_event(phrase,meeting,outcome_url,outcome_date,outcome_quote):
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if phrase in r['question'])
 if original['forecast_as_of_utc']<'2026-07-30':
  bg_url=JUNE;date='June 17, 2026';available='2026-06-18T00:00:00Z';vote='12 – 0 vote'
 else:
  bg_url='https://www.federalreserve.gov/newsevents/pressreleases/monetary20260729a.htm';date='July 29, 2026';available='2026-07-30T00:00:00Z';vote='9 – 3 vote'
 quotes=[date,vote,'maintain the target range for the federal funds rate at 3-1/2 to 3-3/4 percent','Inflation remains elevated','unemployment rate has changed little','conflict in the Middle East']
 if date.startswith('July'):quotes+=['preferred to raise the target range for the federal funds rate by 1/4 percentage point at this meeting']
 a=dated_document(bg_url,quotes,date,available,f'Fed fixed {date} FOMC statement')
 check_source(a,original['forecast_as_of_utc'])
 claims=[dict(text=f'The {date} FOMC statement maintained the federal-funds target range at 3.50–3.75%, with a {vote}. It described solid economic activity, little change in unemployment and elevated inflation, including energy-related supply shocks and uncertainty linked to the Middle East conflict. This release predates the forecast and the {meeting} decision being predicted.',source_ids=[a['source_id']])]
 if date.startswith('July'):claims.append(dict(text='Three July dissenters preferred a 25bp increase. That preference was not the adopted decision: the Committee maintained the range. The dissent is pre-forecast policy context, not a numerical probability of a later hike.',source_ids=[a['source_id']]))
 claims.append(dict(text=f'The contract concerns the upper bound’s change at the specified {meeting} FOMC meeting, rather than a change in the effective rate, a prior meeting or the full calendar year. The frozen criteria retain rounding and missing-statement fallback rules. No future decision or probability is inferred from the previous policy statement.',source_ids=[a['source_id']]))
 official=acquired(outcome_url,[outcome_date,outcome_quote])
 native,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[official,native],f'{dict(July="2026-07-29",September="2026-09-16",October="2026-10-28")[meeting]}T00:00:00Z',f'The exact question, condition and complete native rules match the {meeting} meeting upper-bound change, including the requested bracket. This is a single-meeting target, not a cumulative hike-by-date target.',f'The official {outcome_date} statement states: {outcome_quote}. The exact contract is closed and UMA-resolved with vector {m["outcomePrices"]}, agreeing with the provider label.','The most recent reviewed pre-forecast FOMC release establishes rate baseline, macro context and vote/dissent information; outcome documents remain separate.',limits=['Dated fixed official releases establish publication versions; no contemporaneous archive capture of current HTML navigation is claimed.','Original crowd-observation age is retained.'],context_level='primary_policy_and_macro_context',label_evidence_kind='primary_document_and_native_settlement')

def july_event(phrase):
 return later_meeting_event(phrase,'July','https://www.federalreserve.gov/newsevents/pressreleases/monetary20260729a.htm','July 29, 2026','maintain the target range for the federal funds rate at 3-1/2 to 3-3/4 percent')

def september_event(phrase):
 return later_meeting_event(phrase,'September','https://www.federalreserve.gov/newsevents/pressreleases/monetary20260916a.htm','September 16, 2026','raise the target range for the federal funds rate by 1/4 percentage point to 3-3/4 to 4 percent')

def cumulative_hike(question):
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['question']==question)
 july=original['forecast_as_of_utc']>'2026-07-30'
 date='July 29, 2026' if july else 'June 17, 2026'
 url='https://www.federalreserve.gov/newsevents/pressreleases/monetary20260729a.htm' if july else JUNE
 a=dated_document(url,[date,'maintain the target range for the federal funds rate at 3-1/2 to 3-3/4 percent','Inflation remains elevated','unemployment rate has changed little'],date,'2026-07-30T00:00:00Z' if july else '2026-06-18T00:00:00Z',f'Fed fixed {date} FOMC statement')
 check_source(a,original['forecast_as_of_utc'])
 claims=[dict(text=f'The {date} FOMC statement maintained the target federal-funds range at 3.50–3.75%. It described elevated inflation and little change in unemployment. This dated policy baseline was available before the forecast; it does not determine whether any later qualifying hike occurs.',source_ids=[a['source_id']]),dict(text='This question asks whether at least one qualifying increase in the target-range upper bound occurs within its specified window. It is not equivalent to a single meeting’s hike bracket or to the ending rate being higher than the starting rate. A qualifying hike can settle Yes before the full window closes; absence of one so far cannot by itself settle No. The exact window and end-meeting clauses remain in the frozen criteria.',source_ids=[a['source_id']])]
 official=acquired('https://www.federalreserve.gov/newsevents/pressreleases/monetary20260916a.htm',['September 16, 2026','raise the target range for the federal funds rate by 1/4 percentage point to 3-3/4 to 4 percent'])
 native,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[official,native],'2026-09-16T00:00:00Z','The exact native condition, question and full frozen cumulative-hike window match. September 16 is inside the specified window, including the September meeting where applicable. This is not replaced by a net-rate-change condition.',f'The September 16 statement explicitly raised the target range by 25bp, including its upper bound. This positive occurrence suffices inside the contract window. The exact contract is UMA-resolved with vector {m["outcomePrices"]}, agreeing with the dataset label.','The reviewed pre-forecast official statement supplies policy baseline and macro context; background explains the cumulative versus single-meeting distinction.',limits=['No No label is inferred from the absence of a hike before year-end.','Version-specific dated official release, not a contemporaneous archive capture of current HTML.','Original crowd observation timestamps are retained.'],context_level='primary_policy_and_macro_context',label_evidence_kind='primary_document_and_native_settlement')
