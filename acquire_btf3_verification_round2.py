"""Bounded public-source follow-ups for outcome review only; never forecast inputs."""
import concurrent.futures,json
from verify_btf3_remaining_sources import get,CACHE,OUT
SPECS=[('eebf64ff', 'https://www.bundesregierung.de/breg-de/aktuelles/infrastruktur-zukunftsgesetz-2399998'),
 ('987d2afa', 'https://www.cortecostituzionale.it/scheda-pronuncia/2026/147'),
 ('987d2afa', 'https://www.cortecostituzionale.it/scheda-pronuncia/2026/102'),
 ('875db6ec', 'https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2025/0172(COD)'),
 ('875db6ec', 'https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2025/0177(COD)'),
 ('8a03f5c1', 'https://documenti.camera.it/leg19/dossier/testi/AC0469f.htm'),
 ('8a03f5c1', 'https://www.camera.it/leg19/126?ancora=&idDocumento=2822&leg=19'),
 ('3d8d6853', 'https://www.inecnigeria.org/elections/off-cycle-2026'),
 ('3d8d6853',
  'https://wp1.inecnigeria.org/amended-final-list-of-candidates-for-the-20th-june-2026-ekiti-governorship-election/'),
 ('3d8d6853',
  'https://www.channelstv.com/2026/06/20/ekiti-decides-14-parties-in-contest-as-inec-begins-election-materials-distribution-to-polling-units/'),
 ('d8d1e6cc', 'https://www.congreso.es/docu/tramit/LegXV/AT/ATCD_15_PL_20260528.pdf'),
 ('d8d1e6cc', 'https://www.congreso.es/es/opendata/votaciones?targetDate=28%2F05%2F2026&targetLegislatura=XV'),
 ('9342a658', 'https://www.sos.mo.gov/CMSImages/Elections/Petitions/2026-R004WebCert.pdf'),
 ('9342a658', 'https://www.supremecourt.gov/DocketPDF/26/26A388/425361/20260923131458014_1-26A388%20-%20Appendix.pdf'),
 ('9e6a11d8',
  'https://www.whitehouse.gov/presidential-actions/2026/06/further-adjusting-the-tariff-regimes-for-imports-of-aluminum-steel-and-copper-into-the-united-states/'),
 ('d82e2e2b', 'https://www.info.gouv.fr/personnalite/sebastien-lecornu'),
 ('cb02fc66', 'https://www.tasr.sk/tasr-clanok/TASR%3A2026111100000402'),
 ('cb02fc66', 'https://static.slov-lex.sk/pdf/SK/ZZ/2026/71/ZZ_2026_71.pdf'),
 ('d8d1e6cc',
  'https://www.congreso.es/webpublica/opendata/votaciones/Leg15/Sesion183/20260528/Votacion012/VOT_20260528125351.json'),
 ('3d8d6853', 'https://www.inecnigeria.org/documents/uploads-backup/FINAL-AMENDED-EKITI-GOVERNORSHIP-CANDIDATES.pdf'),
 ('9e6a11d8', 'https://www.whitehouse.gov/wp-content/uploads/2026/06/Annex-IV.pdf'),
 ('875db6ec', 'https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference=2025/0176(COD)'),
 ('cb02fc66',
  'https://enrsi.stvr.sk/articles/news/469146/parliament-may-revisit-changes-to-postal-voting-in-current-session'),
 ('8e8f1bb9',
  'https://igad.int/igad-election-observation-mission-to-the-7th-general-election-of-the-federal-democratic-republic-of-ethiopia-held-on-monday-june-1-2026-preliminary-report/'),
 ('8e8f1bb9', 'https://www.ena.et/web/eng/w/eng_9052002'),
 ('e96c95e5',
  'https://www.gob.pe/institucion/jne/noticias/1414770-jne-proclama-a-keiko-fujimori-higuchi-como-presidenta-electa-de-la-republica'),
 ('8e8f1bb9', 'https://www.ena.et/web/eng/w/eng_8959138'),
 ('8e8f1bb9', 'https://www.ebc.et/english/Home/NewsDetails?NewsId=5197'),
 ('9342a658', 'https://caselaw.findlaw.com/court/spr-crt-mis-en-ban/384278.html'),
 ('8e8f1bb9', 'https://apnews.com/article/fbe2744738ec2f011d46ad98b5bef0fa'),
 ('cb02fc66', 'https://www.nrsr.sk/web/Page.aspx?MasterID=10724&sid=zakony%2Fzakon'),
 ('f659c90b', 'https://main.un.org/securitycouncil/en/content/resolutions-adopted-security-council-2026')]
def main():
 es=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));CACHE.mkdir(parents=True,exist_ok=True)
 plan=[dict(event_key=next(e['event_key'] for e in es if e['question_id'].startswith(prefix)),url=url,discovery_origin='curator_primary_record_search_followup_NOT_verified') for prefix,url in SPECS]
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(get,plan))
 (OUT/'round2_outcome_acquisition_DO_NOT_PROMPT.json').write_text(json.dumps(results,indent=2)+'\n')
 for r in results:print(r['event_key'][5:13],r['status'],r['url'],flush=True)
if __name__=='__main__':main()
