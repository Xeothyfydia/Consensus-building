"""Bounded multi-category acquisition; discovery never becomes evidence automatically."""
import concurrent.futures
import datetime as dt
import json
from pathlib import Path
import re
import sys
import urllib.parse
import reconstruct_history as h

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'

def main():
    late='--late' in sys.argv
    prefix='late_' if late else ''
    discoveries=json.loads((DATA/('late_period_discovery.json' if late else 'additional_discovery.json')).read_text())
    prior=[]
    for path in ['data/historical_reconstruction/archive_records.json','data/acquisition/archival_records.json','data/acquisition/targeted_second_pass.json']:
        p=ROOT/path
        if p.exists():prior+=json.loads(p.read_text())
    successful={(r['event_id'],h.canonical(r['original_url'])) for r in prior if r.get('review_payload_file') and r.get('status')=='archived_payload_retrieved_pending_review'}
    path=DATA/(prefix+'archive_acquisition.json');results=json.loads(path.read_text()) if path.exists() else []
    done={(r['event_id'],h.canonical(r['original_url'])) for r in results};queue=[];all_leads=[]
    for event in discoveries:
        if not event.get('id'):continue
        candidates=[];hosts=set()
        for lead in event.get('candidates',[]):
            url=h.canonical(lead['url']);key=(event['id'],url)
            all_leads.append({'event_id':event['id'],**lead,'historically_verified':False})
            host=urllib.parse.urlsplit(url).hostname
            if host in hosts or key in done or (key in successful and not late):continue
            # URL dates are only a prioritization hint; archive validation is authoritative.
            m=re.search(r'/(20\d\d)[/-](\d\d)[/-](\d\d)',url)
            if m and '-'.join(m.groups())>=event['cutoff']:continue
            if host and any(x in host for x in ['forecast.agenticlearning','forecastingagent','scotus-analytics','scotus.dev']):continue
            hosts.add(host);candidates.append({'event_id':event['id'],'original_url':url,'forecast_cutoff_utc':event['cutoff']+'T00:00:00+00:00','discovery_origin':'training_multisource_discovery'})
            if len(candidates)>=4:break
        queue+=candidates
    # Retry indexed-but-unavailable historical payloads; don't repeatedly probe known forbidden APIs.
    retries=[]
    for r in prior:
        key=(r['event_id'],h.canonical(r['original_url']))
        if r.get('status')=='pre_cutoff_indexed_payload_unavailable' and key not in done and key not in successful:
            retries.append({'event_id':r['event_id'],'original_url':key[1],'forecast_cutoff_utc':r['forecast_cutoff_utc'],'discovery_origin':'retry_indexed_payload_for_training'})
    queue=([] if late else retries[:24])+queue
    unique={}
    for r in queue:unique.setdefault((r['event_id'],r['original_url']),r)
    queue=list(unique.values());h.write(DATA/(prefix+'source_lead_inventory.json'),all_leads);h.write(DATA/(prefix+'archive_request_plan.json'),queue)
    print('Discovery URLs',len(all_leads),'bounded archive checks',len(queue),flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(h.lookup,queue):
            results.append(r);h.write(path,results)
            print(r['event_id'],r['status'],r.get('review_payload_file',''),flush=True)
    print('Acquisition completed',len(results),flush=True)

if __name__=='__main__':main()
