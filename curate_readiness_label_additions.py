"""Curator-selected outcome additions, always kept outside forecast inputs."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def additions(events,validate):
 records=json.loads((ROOT/'training_data/btf3/remaining_outcome_acquisition_DO_NOT_PROMPT.json').read_text())
 e=next(e for e in events if e['event_key'].startswith('btf3:dd1f18f0'));source=next(r for r in records if r['event_key']==e['event_key'] and r['url']=='https://pca-cpa.org/en/cases/284/')
 import hashlib
 text=' '.join((ROOT/source['reading_file']).read_text().split());section=text.split('Award or other decision',1)[1].split('Press Release',1)[0]
 # Read the complete relevant category; a search result or one late ruling alone is insufficient.
 assert '15 May 2026' in section and '31 August 2026' in section
 assert 'Maximum Pondage' in section and 'Order on the Interim Measures Application' in section
 r={k:source[k] for k in ['payload_file','reading_file','payload_sha256']};r.update(event_key=e['event_key'],source_url=source['url'],criteria_sha256=hashlib.sha256(e['resolution_criteria'].encode()).hexdigest(),adjudicated_label=0,provider_label=0.0,agrees_with_provider=True,reason='The official case repository lists the treaty-status award and interim-measures order on August 31, after the July 1 deadline. The May 15 maximum-pondage award concerns a different phase. Procedural orders and press releases are explicitly excluded by the original criteria.',support_locators=['Award or other decision','Maximum Pondage','15 May 2026','Order on the Interim Measures Application','31 August 2026'],adjudication_status='source_verified_by_curator',reviewer='AI-assisted source adjudication; no independent human certification claimed',forecast_input_forbidden=True,source_availability_basis='Current official repository catalog, used solely to audit historical outcomes.',limits='This does not establish exact first-public posting hours. Publication dates and category/phase distinctions were reviewed in the complete relevant catalog section.')
 validate(r);result=[r]
 acquired=json.loads((ROOT/'training_data/lifecycle_v3/outcome_followup_acquisition_DO_NOT_PROMPT.json').read_text())
 specs=[
 ('metaculus:42088','https://www.fec.gov/legal-resources/court-cases/national-republican-senatorial-committee-et-al-v-federal-election-commission-et-al-22-639/',1,'2026-06-30',['On June 30, 2026','limits violate the First Amendment'], 'The FEC official case history states that the Supreme Court held coordinated-party expenditure limits unconstitutional on June 30, satisfying the expansion-of-permissible-activity condition.'),
 ('metaculus:24819','https://ustr.gov/about/policy-offices/press-office/press-releases/2026/july/ambassador-greer-issues-statement-usmca-joint-review',0,'2026-07-01',['July 01, 2026','As a result, the USMCA is not renewed.'], 'USTR reports that the parties met for the July 1 joint review and the United States declined renewal, so the review ended without extension. This is not a claim that the treaty terminated.'),
 ('metaculus:40695','https://www.federalreserve.gov/newsevents/pressreleases/other20260515a.htm',0,'2026-05-15',["As Chair Jerome H. Powell's term as chair concludes",'temporary action to name the incumbent'], 'The Federal Reserve identifies Powell as the incumbent when his chair term concludes and names him chair pro tempore on May 15. He did not leave the chair before the term ended. The provider’s May 14 resolution date precedes this conclusive official confirmation; the actual outcome-date audit uses May 15 instead.')]
 specs += [
 ('metaculus:40967','https://www.gov.uk/government/people/keir-starmer',1,'2026-07-20',['5 July 2024 to 20 July 2026'], 'The official government biography states that Starmer served as Prime Minister until July 20, 2026, satisfying cessation before January 2027.'),
 ('metaculus:40730','https://commonslibrary.parliament.uk/research-briefings/sn03938/',1,'2026-07-09',['2026 leadership election','nomination period for a new party leader would be 9 July to 16 July','confirmed as the new leader'], 'The House of Commons Library documents the 2026 leadership-election process, its nomination period and confirmation of the sole nominated candidate. This supports Yes even without a contested membership ballot. The exact first formal opening day remains bounded rather than inferred from Starmer’s resignation announcement alone.'),
 ('metaculus:41804','https://www.nobelprize.org/prizes/peace/2026/press-release/',0,'2026-10-09',['9 October 2026','to Navanethem “Navi” Pillay'], 'The designated NobelPrize.org announcement names Navi Pillay as the 2026 Peace Prize recipient; the Emergency Response Rooms are not named as a recipient.'),
 ('metaculus:22310','https://www.tse.jus.br/comunicacao/noticias/2026/Outubro/presidente-do-tse-anuncia-reeleicao-de-lula-e-faz-balanco-do-2o-turno-das-eleicoes-2026',1,'2026-10-26',['Luiz Inácio Lula da Silva (PT) foi reeleito','O resultado foi anunciado neste domingo (25)'], 'The TSE announces Lula’s reelection in the October 25 runoff, with 51.79% of valid votes. The provider’s October 3 date precedes the vote and cannot be used as the actual resolution date. The Senate reports the TSE declaration at 21:08 Brasilia time, which is October 26 at 00:08 UTC.'),
 ('metaculus:43682','https://www.supremecourt.gov/opinions/25pdf/24-1068_n7ip.pdf',1,'2026-06-25',['FIFRA expressly preempts','reversed and remanded','June 25, 2026'], 'The Supreme Court’s merits opinion reverses the judgment against Monsanto and holds the state-law failure-to-warn claim preempted, meeting the petitioner-favouring outcome criterion.')]
 provider={json.loads(s)['event_key']:json.loads(s) for s in (ROOT/'training_data/outcome_labels_DO_NOT_PROMPT.jsonl').read_text().splitlines()}
 for key,url,value,day,locators,reason in specs:
  event=next(e for e in events if e['event_key']==key);source=next(r for r in acquired if r['source_url']==url and r.get('payload_file'))
  if float(provider[key]['resolved_to'])!=value:raise ValueError('Provider conflict needs separate review')
  record={k:source[k] for k in ['source_url','payload_sha256','payload_file','reading_file']}
  record.update(event_key=key,criteria_sha256=hashlib.sha256(event['resolution_criteria'].encode()).hexdigest(),adjudicated_label=value,provider_label=float(provider[key]['resolved_to']),agrees_with_provider=True,actual_resolution_date=day,provider_reported_resolution_date=provider[key]['resolution_date'],provider_resolution_date_conflict=provider[key]['resolution_date']!=day,reason=reason,support_locators=locators,adjudication_status='source_verified_by_curator',reviewer='AI-assisted source adjudication; no independent human certification claimed',forecast_input_forbidden=True,source_availability_basis='Current official historical record, admissible solely for outcome adjudication.',limits='No exact first-public posting hour asserted. Outcome-source content remains isolated from forecast packets.')
  if key=='metaculus:40967':record.update(supersedes_conservative_timing_bound=True,timing_review_reason='A June 22 intention to resign is distinct from the target event of actually ceasing to hold office. The official biography records cessation on July 20.')
  if key=='metaculus:40730':
   record.pop('actual_resolution_date');record.update(outcome_verified_by_date='2026-07-09',provider_resolution_date_conflict=None,provider_resolution_date_status='Exact first formal opening day unconfirmed; conclusive formal nomination process documented by July 9.',conservative_forecast_exclusion_utc='2026-06-22T00:00:00+00:00')
  elif key=='metaculus:22310':
   corroboration=next(x for x in acquired if x['source_url']=='https://www12.senado.leg.br/noticias/materias/2026/10/25/lula-e-reeleito-para-quarto-mandato-de-presidente')
   record.update(actual_resolution_at_utc='2026-10-26T00:08:00+00:00',actual_resolution_date_local='2026-10-25',actual_resolution_timezone='America/Sao_Paulo',conservative_forecast_exclusion_utc='2026-10-25T00:00:00+00:00',supersedes_provider_resolution_date=True)
   second={k:corroboration[k] for k in ['source_url','payload_sha256','payload_file','reading_file']};second['support_locators']=['21h08','25/10/2026']
   record['supporting_sources']=[{k:record[k] for k in ['source_url','payload_sha256','payload_file','reading_file','support_locators']},second]
  elif record['provider_resolution_date_conflict']:record['supersedes_provider_resolution_date']=True
  validate(record);result.append(record)
 return result
