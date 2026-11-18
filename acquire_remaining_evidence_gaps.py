"""Bounded fresh-URL research for events with no admitted source.
Skips previously attempted canonical URLs, known paywall/platform domains,
and URL-dated articles on/after the selected historical cutoff.
"""
import concurrent.futures
import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import reconstruct_history as h
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

def identity(url):
 p=urlsplit(h.canonical(url));return (p.netloc.lower().removeprefix('www.'),p.path.rstrip('/'),p.query)

def main():
 path=OUT/'archive_acquisition.json';records=json.loads(path.read_text());seen={identity(r['original_url']) for r in records}
 cover=json.loads((OUT/'evidence_coverage.json').read_text());missing={r['event_key'] for r in cover if not r['reviewed_sources'] and not r['target_quarantine']}
 screens={r['event_key']:r for r in json.loads((OUT/'timing_screen_AUDIT_ONLY.json').read_text())}
 sources=json.loads((OUT/'event_analyst_discovery.json').read_text())+json.loads((OUT/'targeted_analyst_discovery.json').read_text())
 queue=[]
 for key in sorted(missing):
  cutoffs=screens.get(key,{}).get('eligible_checkpoint_cutoffs',[])
  cutoff=max(cutoffs) if cutoffs else '2026-10-01T00:00:00+00:00'
  candidates=[c for r in sources if r['event_key']==key for c in r['candidates']]
  hosts=set()
  for c in candidates:
   url=h.canonical(c['url']);host=urlsplit(url).hostname or ''
   if identity(url) in seen or host in hosts:continue
   if any(host==x or host.endswith('.'+x) for x in ['wikipedia.org','metaculus.com','polymarket.com','kalshi.com','facebook.com','youtube.com','reddit.com','x.com','ft.com','wsj.com','washingtonpost.com']):continue
   date=re.search(r'/(20\d\d)[/-](\d\d)[/-](\d\d)',url)
   if date and '-'.join(date.groups())>=cutoff[:10]:continue
   seen.add(identity(url));hosts.add(host);queue.append({'event_id':key,'original_url':url,'forecast_cutoff_utc':cutoff,'discovery_origin':'fresh_url_remaining_gap_pass','discovery_title':c['title']})
   if len(hosts)>=3:break
 h.write(OUT/'remaining_gap_source_plan.json',queue);print('fresh remaining-gap URLs',len(queue),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for r in pool.map(h.lookup,queue):records.append(r);h.write(path,records);print(r['event_id'],r['status'],flush=True)
if __name__=='__main__':main()
