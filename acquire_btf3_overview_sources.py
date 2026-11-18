"""Prioritize the dataset overview's citations, without treating them as verified opinions."""
import concurrent.futures,json,re
from pathlib import Path
from urllib.parse import urlsplit
import reconstruct_history as h
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/btf3'

def main():
 packets=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
 queued=json.loads((OUT/'opinion_archive_plan.json').read_text());avoid={h.canonical(r['original_url']) for r in queued}
 for filename in ['training_data/expansion/archive_acquisition.json','training_data/archive_acquisition.json']:
  p=ROOT/filename
  if p.exists():avoid.update(h.canonical(r['original_url']) for r in json.loads(p.read_text()) if r.get('status')!='archived_payload_retrieved_pending_review')
 queue=[]
 for e in packets:
  urls=list(dict.fromkeys(re.findall(r'https?://[^\s\)\]<>"\\]+',e['dataset_overview'])))
  hosts=set()
  for u in urls:
   url=h.canonical(u);host=urlsplit(url).hostname or ''
   if url in avoid or host in hosts or any(x in host for x in ['wikipedia.org','ft.com','wsj.com']):continue
   m=re.search(r'/(20\d\d)[/-](\d\d)[/-](\d\d)',url)
   if m and '-'.join(m.groups())>=e['information_cutoff_utc'][:10]:continue
   hosts.add(host);avoid.add(url);queue.append({'event_id':e['event_key'],'original_url':url,'forecast_cutoff_utc':e['information_cutoff_utc'],'discovery_origin':'btf3_provider_overview_citation','role_hint':'overview_reference_pending_body_review'})
   if len(hosts)>=2:break
 path=OUT/'overview_citation_acquisition.json';records=json.loads(path.read_text()) if path.exists() else [];done={(r['event_id'],r['original_url']) for r in records};todo=[r for r in queue if (r['event_id'],r['original_url']) not in done]
 h.write(OUT/'overview_citation_plan.json',queue);print('overview citation requests',len(todo),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for r in pool.map(h.lookup,todo):records.append(r);h.write(path,records);print(r['event_id'],r['status'],flush=True)
if __name__=='__main__':main()
