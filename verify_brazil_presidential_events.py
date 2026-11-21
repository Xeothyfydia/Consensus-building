"""Review related presidential targets individually against archived campaign evidence."""
import copy,json
from verify_simple_forecasting_events import BASE,OUT,rows,check_source
from verify_diverse_elections import exact_native
from curate_simple_event_verification import admit
TARGETS={
"Will Flavio Bolsonaro qualify for Brazil's presidential runoff?":('2026-10-04','Qualifying for the second round is distinct from winning either round.'),
"Will Luiz Inácio Lula da Silva qualify for Brazil's presidential runoff?":('2026-10-04','Qualifying for the second round is distinct from winning either round.'),
'Will Flávio Bolsonaro finish in second place in the first round of the 2026 Brazilian presidential election?':('2026-10-04','Exactly second in first-round vote rank is distinct from overall victory or a generic top-two event.'),
'Will Luiz Inácio Lula da Silva finish in second place in the first round of the 2026 Brazilian presidential election?':('2026-10-04','Exactly second in first-round vote rank is distinct from overall victory or a generic top-two event.'),
'Will Flávio Bolsonaro win the 2026 Brazilian presidential election?':('2026-10-25','Overall presidential victory includes any required second round, rather than only first-round vote rank.'),
'Will Flavio Bolsonaro win the most votes in the first round of the 2026 Brazil presidential election?':('2026-10-04','First-round vote plurality is distinct from an outright majority or overall presidential victory.'),
'Will Lula win the most votes in the first round of the 2026 Brazil presidential election?':('2026-10-04','First-round vote plurality is distinct from an outright majority or overall presidential victory.')}

def verify_one(question):
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['question']==question)
 previous=next(r for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text()) if r['event_key']=='metaculus:22310')
 sources=copy.deepcopy(previous['background_sources']);a=sources[0]
 check_source(a,original['forecast_as_of_utc'])
 claims=[dict(text='Reuters reporting archived on May 19, 2026 discussed President Luiz Inácio Lula da Silva and Senator Flávio Bolsonaro as leading candidates for the October presidential election. It explained that if no candidate receives more than 50% of valid votes, the top two proceed to a runoff. This is dated campaign and election-mechanism context, not an outcome declaration.',source_ids=[a['source_id']]),dict(text='The archived report described an AtlasIntel/Bloomberg survey of 5,032 people conducted May 13–18, with potential-runoff voting intention of 48.9% for Lula and 41.8% for Flávio Bolsonaro and a reported one-percentage-point margin of error. These are an old survey’s vote shares, not win probabilities or current polling at this later forecast. The report also described a different April survey, illustrating that these figures are not fixed election outcomes.',source_ids=[a['source_id']]),dict(text=TARGETS[question][1]+' The exact native settlement criteria supplied with the question remain controlling; survey shares from a hypothetical runoff must not be substituted for first-round results or a probability of qualifying.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],sources,claims,[outcome],TARGETS[question][0]+'T00:00:00Z','The exact native condition, question and full frozen criteria match this specific Brazilian presidential target. '+TARGETS[question][1],f'The exact contract is closed and explicitly UMA-resolved with binary settlement vector {m["outcomePrices"]}, agreeing with the provider label. No numerical vote result is invented from the settlement.','A captured pre-forecast Reuters campaign report supplies named leading candidates, survey method/date, election mechanism and the distinction between vote shares and forecast probabilities.',limits=['The May survey is deliberately labelled historical; background is not a full campaign history or latest polling at the forecast date.','This is native-platform outcome verification, not an independent official vote-count audit.','Related first-round, qualification and overall-election contracts remain in the same Brazil family and split.'],context_level='archived_campaign_and_poll_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())}
 for original in rows(BASE/'event_inputs.jsonl'):
  if original['question'] in TARGETS and original['event_key'] not in done:
   verify_one(original['question'])
