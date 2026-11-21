"""Sequential reviews of clearly defined rank/overall-winner questions only."""
import json
from verify_simple_forecasting_events import BASE,OUT,rows
from verify_diverse_elections import historical,exact_native
from curate_simple_event_verification import admit
CANDIDATES={
 'Renan Santos':('Renan Santos','Mission Party (Brazil)',5),
 'Ronaldo Caiado':('Ronaldo Caiado','Social Democratic Party (Brazil, 2011)',3),
 'Romeu Zema':('Romeu Zema','New Party (Brazil)',4),
 'Augusto Cury':('Augusto Cury','Avante (political party)',6),
}
TARGETS={
'Will Renan Santos finish in third place in the first round of the 2026 Brazilian presidential election?':('Renan Santos','third'),
'Will Renan Santos finish in second place in the first round of the 2026 Brazilian presidential election?':('Renan Santos','second'),
'Will Renan Santos win the 2026 Brazilian presidential election?':('Renan Santos','overall'),
'Will Ronaldo Caiado finish in third place in the first round of the 2026 Brazilian presidential election?':('Ronaldo Caiado','third'),
'Will Ronaldo Caiado win the 2026 Brazilian presidential election?':('Ronaldo Caiado','overall'),
'Will Romeu Zema finish in third place in the first round of the 2026 Brazilian presidential election?':('Romeu Zema','third'),
'Will Augusto Cury finish in second place in the first round of the 2026 Brazilian presidential election?':('Augusto Cury','second'),
}

def verify_one(original):
 candidate,role=TARGETS[original['question']];name,party,number=CANDIDATES[candidate]
 criteria=original['resolution_criteria']
 if role=='overall':
  if 'listed candidate that wins this election' not in criteria or 'any potential second round' not in criteria:raise ValueError('Overall target wording requires further review')
  distinction='The target is overall presidential victory including a required second round, not first-round vote rank.'
 else:
  if f'{role}-most valid votes' not in criteria or f'{role}-highest finishing position' not in criteria:raise ValueError('Ranking target wording requires further review')
  distinction=f'The target is exactly {role} place in first-round valid votes. The frozen rule ranks by valid votes and breaks a tie alphabetically by last names. This is not an overall-election winner or a vote-share bracket.'
 a,text=historical('2026 Brazilian general election','2026-07-19T00:05:55+00:00')
 a['support_quotes']=['| election_date = 4 October 2026',f'| candidate{number}    = [[{name}]]',f'| party{number}        = {party}','If no candidate for president or governor receives the majority of the valid votes in the first round, a [[runoff election]] will be held on 25 October 2026.']
 claims=[dict(text=f'The pinned pre-forecast July election overview scheduled Brazil’s general election for October 4, 2026, with an October 25 runoff if no presidential candidate receives a majority of valid first-round votes. It listed {name} with {party} in its prospective candidate overview. This was a historical campaign listing, not final TSE ballot certification or an election outcome.',source_ids=[a['source_id']]),dict(text=distinction+' Candidate/party identification in a pre-election overview is not a win probability. No current polling, final registration status or later withdrawal is inferred from that listing. The supplied TSE ambiguity and June 2027 fallback provisions remain unchanged.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[outcome],'2026-10-04T00:00:00Z','Exact condition, question and full frozen criteria match. '+distinction,f'The exact native market is closed and UMA-resolved with binary settlement vector {m["outcomePrices"]}, matching the provider label.','Pinned pre-forecast candidate/party context and election mechanism support an unambiguous target. A separate inconsistent first-round-win/margin record was excluded rather than generalized into this workflow.',limits=['Historical prospective candidate overview, not final ballot certification or a comprehensive polling/campaign dossier.','Native contract settlement verified, not an independent official candidate vote-count audit.'],context_level='historical_candidate_and_election_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':
 done={r['event_key'] for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())}
 for original in rows(BASE/'event_inputs.jsonl'):
  if original['question'] in TARGETS and original['event_key'] not in done:verify_one(original)
