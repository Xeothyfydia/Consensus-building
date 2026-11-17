"""Second targeted pass: independent original analyst publications, no model calls."""
import concurrent.futures
import json
import reconstruct_history as h

LEADS=[
 ('42088','https://www.dailysignal.com/2025/12/09/vance-2028-buzz-scotus-arguments-during-campaign-spending-limits-case/'),
 ('42088','https://rollcall.com/2025/12/09/supreme-court-mixed-on-striking-down-party-coordination-rule/'),
 ('42088','https://www.everycrsreport.com/reports/LSB11419.html'),

 ('24819','https://ielp.worldtradelaw.net/2026/04/usmca-review-and-extension-predictions/'),
 ('24819','https://www.mufgamericas.com/sites/default/files/document/mufgamericas_com/2026-04/USMCA_Renewal_Risk_is_Real.pdf'),
 ('24819','https://apusazublob01.blob.core.windows.net/files/Agenda360/2026-USMCA-Review-APCO-Agenda360.pdf'),
 ('24819','https://www.rbccm.com/assets/rbccm/docs/fx/currency-report-card.pdf'),
 ('42088','https://www.jdsupra.com/legalnews/potential-for-major-changes-in-campaign-9637754/'),
 ('24819','https://www.agri-pulse.com/ext/resources/newsletters/pdfs/newsletter-issue-Your-Agri-Pulse-newsletter-April-22-2026-ZHctOTYzNQ-2026-04-22.pdf'),
]

def main():
    dest=h.ROOT/'data/acquisition/targeted_second_pass.json'
    existing=json.loads(dest.read_text()) if dest.exists() else []
    known={(r['event_id'],r['original_url']) for r in existing}
    todo=[{'event_id':eid,'original_url':url,'forecast_cutoff_utc':'2026-05-10T00:00:00+00:00','discovery_origin':'targeted_original_analyst_publication_search_2026-11-17'} for eid,url in LEADS if (eid,url) not in known]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(h.lookup,todo):
            existing.append(r);h.write(dest,existing)
            print(r['event_id'],r['status'],r.get('review_payload_file'),flush=True)

if __name__=='__main__':main()
