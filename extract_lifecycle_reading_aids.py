"""Extract only captured bytes into ignored reading aids; retrieval is not review."""
import hashlib,json,re,subprocess
from pathlib import Path
from html.parser import HTMLParser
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
class Headings(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.parts=[]
 def handle_starttag(self,tag,attrs):
  if tag=='h1':self.depth+=1
 def handle_endtag(self,tag):
  if tag=='h1':self.depth=max(0,self.depth-1)
 def handle_data(self,data):
  if self.depth:self.parts.append(data.strip())
def html_reading(html):
 a=Main();a.feed(html);b=Text();b.feed(html);h=Headings();h.feed(html)
 article='\n'.join(a.article);main='\n'.join(a.main);full='\n'.join(b.parts)
 headline_terms=set(re.findall(r'\w{4,}', ' '.join(h.parts).casefold()))
 def matches(text):return not headline_terms or len(headline_terms & set(re.findall(r'\w{4,}',text.casefold())))/len(headline_terms)>=0.7
 # Related-story cards also use <article>. Do not let them hide the page's actual body.
 for candidate in [article,main]:
  if len(candidate)>400 and matches(candidate):return candidate,full
 return full,full
def main():
 CACHE.mkdir(parents=True,exist_ok=True);records=json.loads((OUT/'archive_acquisition_DO_NOT_PROMPT.json').read_text());queue={}
 imports=OUT/'focused_archive_imports_DO_NOT_PROMPT.json'
 if imports.exists():records+=json.loads(imports.read_text())
 for r in records:
  if not r.get('review_payload_file'):continue
  body=(ROOT/r['review_payload_file']).read_bytes();sha=hashlib.sha256(body).hexdigest()
  if sha!=r['payload_sha256']:raise ValueError('Archive byte hash mismatch')
  target=CACHE/(sha+'.txt');decoded=decode_payload(body,r.get('content_encoding'))
  if decoded.startswith(b'%PDF'):
   pdf=CACHE/(sha+'.pdf');pdf.write_bytes(decoded);subprocess.run(['pdftotext','-layout',str(pdf),str(target)],check=True,capture_output=True)
  else:
   focused,full=html_reading(decode_html(decoded));target.write_text(focused);(CACHE/(sha+'.full.txt')).write_text(full)
  key=(r['event_id'],sha,r['original_url']);item=dict(event_key=r['event_id'],url=r['original_url'],capture_timestamp=r['payload_capture_timestamp'],payload_sha256=sha,payload_file=r['review_payload_file'],reading_file=str(target.relative_to(ROOT)),full_reading_file=str((CACHE/(sha+'.full.txt')).relative_to(ROOT)) if not decoded.startswith(b'%PDF') else str(target.relative_to(ROOT)),phase=r['phase'],reading_issues=readability_issues(target.read_text(errors='replace')),status='not_yet_curator_reviewed')
  if key not in queue or item['capture_timestamp']<queue[key]['capture_timestamp']:queue[key]=item
  if queue.get(key) is item:
   item['payload_replay_mode']=r.get('payload_replay_mode','identity')
   item['article_body_review_required']=True
   item['archive_wrapper_must_not_be_summarized']=item['payload_replay_mode']=='standard_with_archive_wrapper'
 (OUT/'reading_queue_DO_NOT_PROMPT.json').write_text(json.dumps(list(queue.values()),indent=2)+'\n');print('Unique captured versions:',len(queue))
if __name__=='__main__':main()
