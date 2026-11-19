"""Offline extraction of already acquired BTF-3 source versions for curator review."""
import gzip,hashlib,json,subprocess
from pathlib import Path
from btf3_payloads import decode_payload,readability_issues
from extract_training_review_text import Text
from extract_expansion_main import Main
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/btf3'

def main():
 rows=json.loads((OUT/'opinion_archive_acquisition.json').read_text())
 extra=OUT/'overview_citation_acquisition.json'
 if extra.exists():rows+=json.loads(extra.read_text())
 for filename in ['audit_source_acquisition.json','supplemental_source_acquisition.json','replacement_source_acquisition.json']:
  extra=OUT/filename
  if extra.exists():rows+=json.loads(extra.read_text())
 folder=ROOT/'work/btf3/reading';folder.mkdir(exist_ok=True);queue=[]
 for r in rows:
  if not r.get('review_payload_file'):continue
  body=(ROOT/r['review_payload_file']).read_bytes()
  if hashlib.sha256(body).hexdigest()!=r['payload_sha256']:raise ValueError('Hash mismatch')
  body=decode_payload(body,r.get('content_encoding'))
  target=folder/(r['payload_sha256']+'.txt')
  if body.startswith(b'%PDF'):
   pdf=folder/(r['payload_sha256']+'.pdf');pdf.write_bytes(body);subprocess.run(['pdftotext','-layout',str(pdf),str(target)],capture_output=True,check=False)
  else:
   text=body.decode(errors='replace');p=Text();p.feed(text);full='\n'.join(p.parts);m=Main();m.feed(text);article='\n'.join(m.article);main='\n'.join(m.main);chosen=main if len(main)>len(article) and len(main)>400 else article if len(article)>400 else main if len(main)>400 else full
   target.write_text(chosen)
  queue.append({'event_key':r['event_id'],'original_url':r['original_url'],'capture_timestamp':r['payload_capture_timestamp'],'payload_sha256':r['payload_sha256'],'payload_file':r['review_payload_file'],'reading_file':str(target.relative_to(ROOT)),'role_hint':r.get('role_hint'),'content_encoding':r.get('content_encoding'),'reading_issues':readability_issues(target.read_text(errors='replace')),'review_status':'pending'})
 (OUT/'reading_queue.json').write_text(json.dumps(queue,indent=2)+'\n');print('reading files',len(queue))
 for i,r in enumerate(queue):print(i,r['event_key'][5:13],r['role_hint'],r['original_url'])
if __name__=='__main__':main()
