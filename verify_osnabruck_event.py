"""Osnabrück mayor question with prior-election primary and pinned context."""
from verify_diverse_elections import historical,exact_native
from verify_simple_forecasting_events import BASE,rows
from curate_simple_event_verification import admit
from curate_diverse_event_verification import dated_document

def verify():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'Pötter' in r['question'])
 a,text=historical('Osnabrück',original['forecast_as_of_utc'])
 a['support_quotes']=['|mayor             = Katharina Pötter','|leader_term       = 2021&ndash;26','|party             = CDU','|Bürgermeistertitel = {{langr |de |Oberbürgermeister}}']
 b=dated_document('https://wahlen.statistik.niedersachsen.de/SW2021/reports/DW/DW_Uebersicht.pdf',['Direktwahlen 2021 in Niedersachsen','Verzeichnis der gewählten Bewerberinnen / Bewerber','404000 Osnabrück, Stadt Wahlsieg Katharina Pötter CDU','13.10.2021 10:26'],'13.10.2021 10:26','2022-01-01T00:00:00Z','Lower Saxony statistical office 2021 direct-election winners report, fixed SW2021 PDF dated October 13, 2021')
 claims=[dict(text='The Lower Saxony statistical office’s fixed October 2021 direct-election report lists Katharina Pötter of CDU as winner for Osnabrück. A separately pinned pre-forecast city overview identifies her as mayor (Oberbürgermeister) with the recorded 2021–2026 term. The primary report corroborates historical elected status rather than relying only on a current officeholder page.',source_ids=[a['source_id'],b['source_id']]),dict(text='The frozen 2026 contract schedules first-round mayoral voting for September 13, with a September 27 runoff if no candidate receives more than half the valid first-round votes. It resolves on becoming the next mayor through that election, excluding temporary/interim/placeholder appointments. A 2021 victory or 2026 first-round lead is not substituted for the overall election result.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a,b],claims,[outcome],'2026-09-13T00:00:00Z','The exact native condition, named candidate and full frozen first-round/runoff criteria match Pötter becoming Osnabrück mayor through the 2026 election.',f'The exact contract is closed and UMA-resolved with vector {m["outcomePrices"]}, agreeing with the provider label. The settled contract covers the runoff where applicable.','A prior-cycle primary winners report and pinned pre-forecast incumbent context establish candidate/party/office history and distinguish the two-round target.',limits=['Historical incumbent context rather than a full 2026 campaign/polling dossier.','A conservative January 2022 availability bound is used for the explicitly October 2021 statistical report.','Native 2026 settlement verified, not an independent official 2026 count audit.'],context_level='primary_prior_election_and_incumbency_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':verify()
