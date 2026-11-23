"""Verify formal party selection separately from a declared intention to run."""
from verify_diverse_elections import historical,cached_fetch
from verify_simple_forecasting_events import BASE,rows,check_source
from curate_simple_event_verification import acquired,admit

def verify():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='metaculus:43984')
    background,_=historical('Flávio Bolsonaro',original['forecast_as_of_utc'])
    background['support_quotes']=['| office = [[Brazilian Senate|Senator]] for [[Rio de Janeiro (state)|Rio de Janeiro]]','| term_start = 1 February 2019','| party = [[Liberal Party (Brazil, 2006)|PL]] (2021–present)','In December 2025, Bolsonaro announced his candidacy for the [[2026 Brazilian general election|2026 Brazilian presidential election]], with the endorsement of his father.']
    check_source(background,original['forecast_as_of_utc'])
    url='https://partidoliberal.org.br/flavio-bolsonaro-fala-em-resgatar-o-brasil-e-varrer-o-pt-na-convencao-do-pl/'
    cached_fetch(url,'official_party_outcome')
    outcome=acquired(url,['25/07/2026','Convenção Nacional do Partido Liberal (PL) que escolheu o senador Flávio Bolsonaro (PL-RJ) como candidato à Presidência da República'])
    check_source(outcome)
    claims=[dict(text='The pinned pre-July-5 biography identifies Flávio Bolsonaro as a Rio de Janeiro senator since February 2019 and a PL politician since 2021. It records his December 2025 announcement of a presidential bid with his father’s endorsement. That earlier declaration and endorsement are distinct from the party formally choosing its presidential nominee.',source_ids=[background['source_id']]),dict(text='The frozen question requires PL officially nominating Flávio for president before August 15, 2026. Personal intention, family endorsement, a campaign launch plan, later electoral registration and winning the presidential election are different conditions. The historical declaration is context for the still-future formal party-selection target; no later convention date or outcome is included in this input.',source_ids=[background['source_id']])]
    return admit(original['event_key'],[background],claims,[outcome],'2026-07-25T00:00:00Z',
        'The original criterion requires an official PL presidential nomination, not electoral victory or registration. The party’s own July 25 convention report explicitly states that its national convention selected Flávio Bolsonaro as presidential candidate.',
        'PL’s official website dates the convention report July 25, 2026 and identifies Flávio as the candidate selected by the national convention. This directly supports Yes before August 15. The report is treated as a primary announcement of the party’s own selection, not as neutral evidence for its campaign rhetoric or a forecast of electoral success.',
        'Pinned senatorial/party identity and the earlier self-declared bid establish relevant background while keeping that declaration separate from formal nomination.',
        limits=['The primary outcome source is the party’s own announcement; partisan characterizations and asserted endorsements are not adopted.', 'No electoral-registration certificate or presidential election outcome is substituted for party nomination.', 'Historical candidate/party context rather than a full pre-convention alliance dossier.', 'No new probability is generated; the original public crowd observation is retained.'],context_level='historical_party_nomination_context',label_evidence_kind='primary_document')

if __name__=='__main__':verify()
