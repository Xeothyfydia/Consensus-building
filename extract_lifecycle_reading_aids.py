"""Extract only captured bytes into ignored reading aids; retrieval is not review."""
import hashlib,json,re,subprocess
from pathlib import Path
from btf3_payloads import decode_payload,readability_issues
from extract_training_review_text import Text
from extract_expansion_main import Main
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3';CACHE=ROOT/'work/lifecycle_v3/reading'
def decode_html(body):
 # Honour declared legacy HTML encodings; never alter archived-byte hashes.
 match=re.search(br'charset\s*=\s*[\"\']?([a-zA-Z0-9_-]+)',body[:10000],re.I)
 encoding=match.group(1).decode('ascii') if match else 'utf-8'
 try:return body.decode(encoding,errors='replace')
 except LookupError:return body.decode('utf-8',errors='replace')
def main():
 CACHE.mkdir(parents=True,exist_ok=True);records=json.loads((OUT/'archive_acquisition_DO_NOT_PROMPT.json').read_text());queue={}
 for r in records:
  if not r.get('review_payload_file'):continue
  body=(ROOT/r['review_payload_file']).read_bytes();sha=hashlib.sha256(body).hexdigest()
  if sha!=r['payload_sha256']:raise ValueError('Archive byte hash mismatch')
  target=CACHE/(sha+'.txt');decoded=decode_payload(body,r.get('content_encoding'))
  if decoded.startswith(b'%PDF'):
   pdf=CACHE/(sha+'.pdf');pdf.write_bytes(decoded);subprocess.run(['pdftotext','-layout',str(pdf),str(target)],check=True,capture_output=True)
  else:
   html=decode_html(decoded);a=Main();a.feed(html);b=Text();b.feed(html);article='\n'.join(a.article);main='\n'.join(a.main);target.write_text(article if len(article)>400 else main if len(main)>400 else '\n'.join(b.parts))
  key=(r['event_id'],sha,r['original_url']);item=dict(event_key=r['event_id'],url=r['original_url'],capture_timestamp=r['payload_capture_timestamp'],payload_sha256=sha,payload_file=r['review_payload_file'],reading_file=str(target.relative_to(ROOT)),phase=r['phase'],reading_issues=readability_issues(target.read_text(errors='replace')),status='not_yet_curator_reviewed')
  if key not in queue or item['capture_timestamp']<queue[key]['capture_timestamp']:queue[key]=item
 (OUT/'reading_queue_DO_NOT_PROMPT.json').write_text(json.dumps(list(queue.values()),indent=2)+'\n');print('Unique captured versions:',len(queue))
if __name__=='__main__':main()
