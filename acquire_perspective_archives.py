"""Acquire a bounded, diverse set of new historical perspective leads.
URL heuristics choose review candidates only; they never establish expertise.
"""
import concurrent.futures
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
import reconstruct_history as history
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'
PUBLIC=['reddit.com','news.ycombinator.com']
COMMENTARY=['substack.com','csis.org','brookings.edu','rusi.org','cnas.org','chathamhouse.org','cfr.org','securitycouncilreport.org','whitecase.com','scotusblog.com','instituteforgovernment.org.uk','swp-berlin.org','carnegieendowment.org','dw.com','aljazeera.com']
def lead_bucket(url):
    host=urlsplit(url).hostname or ''
    if any(host==d or host.endswith('.'+d) for d in PUBLIC):return 'public_discussion_lead'
    if any(host==d or host.endswith('.'+d) for d in COMMENTARY):return 'commentary_lead_author_unverified'
    return 'reporting_or_primary_lead'
def main():
    public='--public' in sys.argv
    discoveries=json.loads((DATA/('public_discussion_discovery.json' if public else 'perspective_discovery.json')).read_text())
    tried=set()
    for p in [DATA/'archive_acquisition.json',DATA/'late_archive_acquisition.json',ROOT/'data/historical_reconstruction/archive_records.json',ROOT/'data/acquisition/archival_records.json',ROOT/'data/acquisition/targeted_second_pass.json']:
        if p.exists():tried.update((r['event_id'],history.canonical(r['original_url'])) for r in json.loads(p.read_text()))
    path=DATA/('public_archive_acquisition.json' if public else 'perspective_archive_acquisition.json');results=json.loads(path.read_text()) if path.exists() else []
    done={(r['event_id'],history.canonical(r['original_url'])) for r in results};queue=[]
    for event in discoveries:
        candidates=[];seen=set()
        for c in event.get('candidates',[]):
            url=history.canonical(c['url']);key=(event['id'],url)
            if key in tried or key in done or url in seen:continue
            seen.add(url);m=re.search(r'/(20\d\d)[/-](\d\d?)[/-](\d\d?)(?:/|-|$)',url)
            if m and '-'.join([m[1],m[2].zfill(2),m[3].zfill(2)])>=event['cutoff']:continue
            host=urlsplit(url).hostname or ''
            if any(bad in host for bad in ['forecast.agenticlearning','scotus-analytics','scotus.dev']):continue
            candidates.append({'event_id':event['id'],'original_url':url,'forecast_cutoff_utc':event['cutoff']+'T00:00:00+00:00','discovery_origin':'perspective_expansion','discovery_title':c['title'],'lead_bucket':lead_bucket(url)})
        chosen=[];hosts=set()
        for bucket,limit in ([('public_discussion_lead',2)] if public else [('public_discussion_lead',1),('commentary_lead_author_unverified',2),('reporting_or_primary_lead',2)]):
            count=0
            for c in candidates:
                if c['lead_bucket']!=bucket:continue
                host=urlsplit(c['original_url']).hostname
                if host in hosts:continue
                hosts.add(host);chosen.append(c);count+=1
                if count>=limit:break
        queue+=chosen
    history.write(DATA/('public_archive_plan.json' if public else 'perspective_archive_plan.json'),queue)
    print('Planned archive checks',len(queue),flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(history.lookup,queue):
            results.append(r);history.write(path,results)
            print(r['event_id'],r['status'],flush=True)
    print('Complete',len(results),flush=True)
if __name__=='__main__':main()
