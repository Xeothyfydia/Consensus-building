"""Archive expanded research leads. Discovery and index metadata are not evidence."""
import concurrent.futures
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit
import reconstruct_history as h
from extract_training_review_text import Text
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

def main():
 rows=list(map(json.loads,(OUT/'independent_event_candidates.jsonl').read_text().splitlines()))
 events={r['event_key']:r for r in rows}
 direct=json.loads((OUT/'direct_platform_candidates_DO_NOT_PROMPT.json').read_text())['candidates']
 for r in direct:
  events[r['event_key']]={'first_information_cutoff_utc':'2026-10-01T00:00:00+00:00' if 'FRANCE' in r['event_key'] else '2026-09-01T00:00:00+00:00','question':r['question']}
 leads=[]
 for r in json.loads((OUT/'archive_request_plan.json').read_text()):
  leads.append({'event_id':r['event_key'],'original_url':h.canonical(r['original_url']),'forecast_cutoff_utc':r['strict_capture_before_utc'],'discovery_origin':'pinned_question_source_link','source_role_hint':'unclassified'})
 discovery=OUT/'event_analyst_discovery.json'
 if discovery.exists() and '--base-only' not in sys.argv:
  for r in json.loads(discovery.read_text()):
   for c in r['candidates']:
    leads.append({'event_id':r['event_key'],'original_url':h.canonical(c['url']),'forecast_cutoff_utc':r['cutoff'],'discovery_origin':'analyst_search','source_role_hint':'commentary_or_reporting_unverified','discovery_title':c.get('title')})
 targeted=OUT/'targeted_analyst_discovery.json'
 if targeted.exists() and '--base-only' not in sys.argv:
  for r in json.loads(targeted.read_text()):
   for c in r['candidates']:
    leads.append({'event_id':r['event_key'],'original_url':h.canonical(c['url']),'forecast_cutoff_utc':r['cutoff'],'discovery_origin':'targeted_analyst_search','source_role_hint':'commentary_or_reporting_unverified','discovery_title':c.get('title')})
 queue=[];seen=set();counts={};target_hosts=set()
 for r in leads:
  host=urlsplit(r['original_url']).hostname or ''
  if any(x in host for x in ['wikipedia.org','metaculus.com','polymarket.com','kalshi.com','x.com','youtube.com','facebook.com','reddit.com']):continue
  # Embedded URL date is a prefilter only; archive/body review determines eligibility.
  date=re.search(r'/(20\d\d)[/-](\d\d)[/-](\d\d)',r['original_url'])
  if date and '-'.join(date.groups())>=r['forecast_cutoff_utc'][:10]:continue
  key=(r['event_id'],r['original_url'],r['forecast_cutoff_utc'])
  if key in seen:continue
  # Keep up to four question-linked and four additional search leads per event.
  bucket=(r['event_id'],r['discovery_origin']);count=counts.get(bucket,0)
  if count>=4:continue
  hostkey=(r['event_id'],r['discovery_origin'],host)
  if r['discovery_origin']=='targeted_analyst_search' and hostkey in target_hosts:continue
  target_hosts.add(hostkey)
  seen.add(key);counts[bucket]=count+1;queue.append(r)
 path=OUT/'archive_acquisition.json';prior=json.loads(path.read_text()) if path.exists() else []
 done={(r['event_id'],r['original_url'],r['forecast_cutoff_utc']) for r in prior}
 todo=[r for r in queue if (r['event_id'],r['original_url'],r['forecast_cutoff_utc']) not in done]
 if '--extract-only' in sys.argv:todo=[]
 else:h.write(OUT/'active_evidence_request_plan.json',queue)
 print('queued',len(todo),'previous',len(prior),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for r in pool.map(h.lookup,todo):
   prior.append(r);h.write(path,prior);print(r['event_id'],r['status'],flush=True)
 extracted=[];folder=ROOT/'work/expansion/extracted';folder.mkdir(parents=True,exist_ok=True)
 for r in prior:
  if not r.get('review_payload_file'):continue
  body=(ROOT/r['review_payload_file']).read_bytes()
  if hashlib.sha256(body).hexdigest()!=r['payload_sha256']:raise ValueError('Payload hash mismatch')
  if body[:2]==b'\x1f\x8b':body=gzip.decompress(body)
  target=folder/(r['payload_sha256']+'.txt')
  if body.startswith(b'%PDF'):
   pdf=folder/(r['payload_sha256']+'.pdf');pdf.write_bytes(body);subprocess.run(['pdftotext','-layout',str(pdf),str(target)],capture_output=True,check=False)
  else:
   parser=Text();parser.feed(body.decode(errors='replace'));target.write_text('\n'.join(parser.parts))
  extracted.append({'event_key':r['event_id'],'url':r['original_url'],'archive_url':r['archive_url'],'capture_timestamp':r['payload_capture_timestamp'],'payload_sha256':r['payload_sha256'],'payload_file':r['review_payload_file'],'extracted_file':str(target.relative_to(ROOT)),'review_status':'pending_main_content_review'})
 h.write(OUT/'source_review_queue.json',extracted)
 print('reviewable',len(extracted),flush=True)
if __name__=='__main__':main()
