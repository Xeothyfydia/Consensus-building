"""Seek new pre-cutoff archives for events with rejected or thin evidence."""
import concurrent.futures,json
import reconstruct_history as h
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
TARGETS={'db1eca8b': ['https://www.scobserver.in/reports/citizenship-amendment-act-supreme-court-schedules-final-hearings-in-may-2026/',
              'https://api.sci.gov.in/officereport/2019/44931/44931_2019_2026-05-05.pdf',
              'https://indianexpress.com/article/legal-news/supreme-court-may-5-hearing-petitions-challenging-caa-assam-tripura-10540949/'],
 '8e8f1bb9': ['https://www.ena.et/web/eng/w/eng_8400399',
              'https://www.ena.et/web/eng/w/eng_8159962',
              'https://africacenter.org/spotlight/en-elections-2026/ethiopia/'],
 '7a32c0d8': ['https://apnews.com/article/97b9bc1675a8efe8e8cf9f14589b8608',
              'https://www.nacion.com/el-pais/rodrigo-chaves-asumira-como-ministro-de-la/LHZOZNLKQZHNHAVH4SVSYNDA2M/story/'],
 '86b49ed4': ['https://gna.org.gh/2026/03/minority-introduces-bill-to-tighten-fiscal-discipline-in-ghana/',
              'https://www.graphic.com.gh/news/politics/ghana-news-no-plan-no-cash-bill-seeks-to-tighten-fiscal-discipline.html'],
 '9342a658': ['https://peoplenotpoliticiansmo.org/breaking-missouri-supreme-court-issues-ruling-in-fair-map-case-as-secretary-of-states-own-data-shows-referendum-is-sufficient/',
              'https://www.sos.mo.gov/CMSImages/Elections/Petitions/2026PreliminaryCounts/2026-R004/5-12-26SignatureTotalsByCounty.pdf'],
 '9aa90ddb': ['https://www.dawan.africa/news/somalias-electoral-commission-announces-polling-dates-for-3-federal-states'],
 '3d8d6853': ['https://www.thecable.ng/inec-obeys-court-order-lists-wole-oluyede-as-ekiti-pdp-guber-candidate/'],
 'e96c95e5': ['https://www.marketscreener.com/news/peru-s-fujimori-and-sanchez-lead-runoff-race-as-count-enters-final-stretch-ce7f5bdedf80f226',
              'https://www.investing.com/news/commodities-news/perus-fujimori-and-sanchez-lead-presidential-runoff-race-as-count-enters-final-stretch-4681262',
              'https://www.gob.pe/institucion/jne/noticias/1383756-comunicado-del-jurado-nacional-de-elecciones',
              'https://www.oas.org/En/media_center/press_release.asp?sCodigo=E-051%2F26',
              'https://theprint.in/world/peru-reviews-disputed-election-ballots-with-final-result-likely-stalled-until-may/2909865/',
              'https://www.investing.com/news/world-news/peru-election-chief-resigns-as-vote-count-drags-on-canal-n-reports-4627113'],
 'ab3eb23a': ['https://www12.senado.leg.br/noticias/materias/2026/04/29/indicacao-de-jorge-messias-ao-stf-e-rejeitada-pelo-senado'],
 'f659c90b': ['https://www.securitycouncilreport.org/whatsinblue/2026/04/the-middle-east-including-the-palestinian-question-quarterly-open-debate-7.php',
              'https://www.securitycouncilreport.org/whatsinblue/2026/05/the-middle-east-including-the-palestinian-question-briefing-and-consultations-23.php',
              'https://www.un.org/unispal/document/amid-a-tenuous-ceasefire-and-soaring-humanitarian-needs-the-security-council-hears-updates-on-transitional-governance-structures-and-reconstruction-efforts-in-gaza/'],
 '875db6ec': ['https://www.consilium.europa.eu/en/press/press-releases/2025/11/26/defence-industry-council-agrees-position-on-simplification-package-to-boost-europe-s-defence-industry-and-readiness/'],
 '8e940ff1': ['https://www.theguardian.com/us-news/2026/may/01/trump-threatens-withdraw-troops-italy-spain-strait-hormuz',
              'https://news.rthk.hk/rthk/en/component/k2/1853262-20260502.htm'],
 'e4a8bbd5': ['https://www.dian.gov.co/Prensa/Paginas/NG-Comunicado-de-Prensa-059-2026.aspx',
              'https://www.dian.gov.co/Contribuyentes-Plus/Documents/7-CONCEPTO-007820-int-703-DE-2026-MAYO-11.pdf',
              'https://www.corteconstitucional.gov.co/relatoria/2026/C-079-26.htm']}
def main():
 es=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));avoid=set()
 for path in (ROOT/'training_data').rglob('*acquisition.json'):
  try:
   rows=json.loads(path.read_text())
   if isinstance(rows,list):avoid.update(h.canonical(r['original_url']) for r in rows if isinstance(r,dict) and r.get('original_url'))
  except (ValueError,OSError):pass
 plan=[]
 for prefix,urls in TARGETS.items():
  e=next(e for e in es if e['question_id'].startswith(prefix))
  for url in urls:
   url=h.canonical(url)
   if url in avoid:continue
   avoid.add(url);plan.append(dict(event_id=e['event_key'],original_url=url,forecast_cutoff_utc=e['information_cutoff_utc'],discovery_origin='targeted_replacement_search_2026-11-19',role_hint='replacement_lead_NOT_verified'))
 path=OUT/'replacement_source_acquisition.json';records=json.loads(path.read_text()) if path.exists() else []
 print('new archive lookups',len(plan),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for r in pool.map(h.lookup,plan):records.append(r);h.write(path,records);print(r['event_id'][5:13],r['status'],flush=True)
if __name__=='__main__':main()
