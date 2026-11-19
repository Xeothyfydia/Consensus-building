"""Acquire bounded follow-up outcome sources; all are forbidden forecast inputs."""
import json,concurrent.futures
from verify_btf3_remaining_sources import get,CACHE,OUT
def main():
 es=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
 specs=[(3,'https://www.everycrsreport.com/files/2026-07-10_R45210_cd41e9253f47240247c474c3320f51f9123dca3d.html'),(18,'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr3633.xml'),(98,'https://www.rbi.org.in/scripts/PublicationsView.aspx?id=23822'),(98,'https://ddindia.co.in/2026/06/rbi-keeps-repo-rate-unchanged-at-5-25-retains-neutral-stance-amid-global-uncertainties/'),(71,'https://somaliatoday.com/security/fighting-erupts-in-baidoa-after-laftagareen-loyalist-attack-2026-05-30/'),(2,'https://sana.sy/en/syria/2318932/'),(55,'https://www.lanacion.com.ar/politica/la-reforma-politica-sigue-estancada-en-el-senado-sin-votos-para-eliminar-las-paso-nid07092026/'),(1,'https://app.primature.gov.mg/premier-ministre/biographie')]
 plan=[dict(event_key=es[i]['event_key'],url=u,discovery_origin='curator_followup_lead_NOT_verified') for i,u in specs]
 CACHE.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p: rows=list(p.map(get,plan))
 (OUT/'followup_outcome_acquisition_DO_NOT_PROMPT.json').write_text(json.dumps(rows,indent=2)+'\n')
 for r in rows: print(r['event_key'][5:13],r['status'],r.get('reading_file'))
if __name__=='__main__':main()
