"""Heuristic reading aids only; curator verifies main-body spans before admission."""
import gzip
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'
class Main(HTMLParser):
 def __init__(self):super().__init__();self.depth=0;self.skip=0;self.article=[];self.main=[];self.a=0;self.m=0
 def handle_starttag(self,t,attrs):
  if t in ['script','style','noscript','nav','footer']:self.skip+=1
  if t=='article':self.a+=1
  if t=='main':self.m+=1
 def handle_endtag(self,t):
  if t in ['script','style','noscript','nav','footer']:self.skip=max(0,self.skip-1)
  if t=='article':self.a=max(0,self.a-1)
  if t=='main':self.m=max(0,self.m-1)
 def handle_data(self,d):
  if self.skip or not d.strip():return
  if self.a:self.article.append(d.strip())
  if self.m:self.main.append(d.strip())
def main():
 rows=json.loads((OUT/'source_review_queue.json').read_text());folder=ROOT/'work/expansion/main';folder.mkdir(parents=True,exist_ok=True)
 for i,r in enumerate(rows):
  raw=(ROOT/r['payload_file']).read_bytes()
  if hashlib.sha256(raw).hexdigest()!=r['payload_sha256']:raise ValueError('hash mismatch')
  if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
  txt=(ROOT/r['extracted_file']).read_text() if (ROOT/r['extracted_file']).exists() else ''
  if not raw.startswith(b'%PDF'):
   p=Main();p.feed(raw.decode(errors='replace'));a='\n'.join(p.article);m='\n'.join(p.main)
   if len(a)>400:txt=a
   elif len(m)>400:txt=m
  # AP footer and recommendations are never grounds for source claims.
  if 'apnews.com' in r['url'] and '\nBy\n' in txt:txt=txt[txt.rfind('\nBy\n')+1:]
  for marker in ['\nMost read\n','\nMore to explore\n','\nTop stories\n','\nRelated topics\n','\nRelated Stories\n']:
   if marker in txt:txt=txt.split(marker)[0]
  target=folder/(r['payload_sha256']+'.txt');target.write_text(txt);r['main_reading_file']=str(target.relative_to(ROOT));r['reading_aid_index']=i
 (OUT/'source_review_queue.json').write_text(json.dumps(rows,indent=2)+'\n')
 print('reading aids',len(rows))
if __name__=='__main__':main()
