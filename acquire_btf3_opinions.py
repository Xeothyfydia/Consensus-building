"""Bounded source acquisition, skipping known failed URLs. No inference or labels.
Domain/URL hints never become verified expert or public arguments automatically.
"""
import collections
import concurrent.futures
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit
import reconstruct_history as h
from extract_training_review_text import Text
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/btf3'

def main():
 events=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));byfamily={r['family'].removeprefix('btf3:'):r for r in events}
 leads=list(map(json.loads,(OUT/'source_leads_REVIEW_QUEUE.jsonl').read_text().splitlines()))
 earlier=[]
 for file in [ROOT/'training_data/expansion/archive_acquisition.json',ROOT/'training_data/archive_acquisition.json',ROOT/'training_data/perspective_archive_acquisition.json']:
  if file.exists():earlier+=json.loads(file.read_text())
 failed={h.canonical(r['original_url']).rstrip('/') for r in earlier if r.get('status')!='archived_payload_retrieved_pending_review'}
 queue=[]
 for e in events:
  for role in ['expert_lead_unverified','official_lead_unverified']:
   choices=[r for r in leads if r['event_key']==e['event_key'] and r['role_hint']==role and r['topic_url_score']>0]
   chosen=next((r for r in choices if h.canonical(r['url']).rstrip('/') not in failed),None)
   if chosen:queue.append({'event_id':e['event_key'],'original_url':h.canonical(chosen['url']),'forecast_cutoff_utc':e['information_cutoff_utc'],'discovery_origin':'btf3_pre_cutoff_index_metadata','role_hint':role,'provider_date_scraped':chosen['date_scraped']})
 public_path=OUT/'public_opinion_discovery.json'
 if public_path.exists():
  for d in json.loads(public_path.read_text()):
   e=byfamily[d['family']];chosen=0
   for r in d['candidates']:
    host=urlsplit(r['url']).hostname or ''
    if host not in ['www.reddit.com','reddit.com','old.reddit.com']:continue
    url=h.canonical(r['url'])
    if url.rstrip('/') in failed:continue
    queue.append({'event_id':e['event_key'],'original_url':url,'forecast_cutoff_utc':e['information_cutoff_utc'],'discovery_origin':'public_discussion_search_unverified','role_hint':'public_lead_unverified','discovery_title':r['title']});chosen+=1
    if chosen>=2:break
 unique={}
 for r in queue:unique.setdefault((r['event_id'],r['original_url']),r)
 queue=list(unique.values());path=OUT/'opinion_archive_acquisition.json';records=json.loads(path.read_text()) if path.exists() else [];done={(r['event_id'],r['original_url']) for r in records}
 todo=[r for r in queue if (r['event_id'],r['original_url']) not in done]
 h.write(OUT/'opinion_archive_plan.json',queue)
 if '--extract-only' in sys.argv:todo=[]
 print('new archive lookups',len(todo),'cached',len(records),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for r in pool.map(h.lookup,todo):records.append(r);h.write(path,records);print(r['event_id'],r['status'],flush=True)
 folder=ROOT/'work/btf3/extracted';folder.mkdir(exist_ok=True);reviews=[]
 for r in records:
  if not r.get('review_payload_file'):continue
  body=(ROOT/r['review_payload_file']).read_bytes()
  if hashlib.sha256(body).hexdigest()!=r['payload_sha256']:raise ValueError('Archived bytes changed')
  if body[:2]==b'\x1f\x8b':body=gzip.decompress(body)
  target=folder/(r['payload_sha256']+'.txt')
  if body.startswith(b'%PDF'):
   pdf=folder/(r['payload_sha256']+'.pdf');pdf.write_bytes(body);subprocess.run(['pdftotext','-layout',str(pdf),str(target)],capture_output=True,check=False)
  else:
   parser=Text();parser.feed(body.decode(errors='replace'));target.write_text('\n'.join(parser.parts))
  reviews.append({'event_key':r['event_id'],'original_url':r['original_url'],'archive_url':'https://web.archive.org/web/'+r['payload_capture_timestamp']+'/'+r['original_url'],'capture_timestamp':r['payload_capture_timestamp'],'payload_sha256':r['payload_sha256'],'payload_file':r['review_payload_file'],'extracted_file':str(target.relative_to(ROOT)),'role_hint':r.get('role_hint'),'review_status':'pending_relevance_authorship_and_reasoning_review','opinion_admitted':False})
 h.write(OUT/'opinion_review_queue.json',reviews)
 summary={'lookup_records':len(records),'payloads_retrieved':len(reviews),'events_with_retrieved_payloads':len({r['event_key'] for r in reviews}),'status_counts':dict(collections.Counter(r['status'] for r in records)),'unreviewed_sources_are_not_expert_opinions':True,'model_calls':0,'spend_usd':0};h.write(OUT/'OPINION_ACQUISITION_STATUS.json',summary);print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
