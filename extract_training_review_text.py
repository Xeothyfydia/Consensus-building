"""Local extraction for human review. Text is not automatically training evidence."""
import gzip
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parent
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','noscript'):self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript'):self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip and data.strip():self.parts.append(data.strip())

def main():
    folder=ROOT/'work/training/extracted';folder.mkdir(exist_ok=True)
    rows=[]
    for name in ['archive_acquisition.json','late_archive_acquisition.json','perspective_archive_acquisition.json','public_archive_acquisition.json','perspective_gap_acquisition.json']:
        path=ROOT/'training_data'/name
        if path.exists():rows.extend(json.loads(path.read_text()))
    previous_path=ROOT/'training_data/source_review_queue.json'
    prior=json.loads(previous_path.read_text()) if previous_path.exists() else []
    old={(r['event_id'],r['payload_sha256']):r for r in prior}
    out=[]
    for row in rows:
        if not row.get('review_payload_file'):continue
        path=ROOT/row['review_payload_file'];body=path.read_bytes()
        if hashlib.sha256(body).hexdigest()!=row['payload_sha256']:
            out.append({'event_id':row['event_id'],'url':row['original_url'],'capture_timestamp':row['capture_timestamp'],'payload_sha256':row['payload_sha256'],'review_status':'excluded_payload_hash_mismatch'})
            continue
        if body[:2]==b'\x1f\x8b':body=gzip.decompress(body)
        target=folder/(path.stem+'.txt')
        if body.startswith(b'%PDF'):
            pdf=folder/(path.stem+'.pdf');pdf.write_bytes(body)
            subprocess.run(['pdftotext','-layout',str(pdf),str(target)],check=False,capture_output=True)
        else:
            parser=Text();parser.feed(body.decode(errors='replace'));target.write_text('\n'.join(parser.parts))
        out.append({'event_id':row['event_id'],'url':row['original_url'],'capture_timestamp':row['capture_timestamp'],'payload_sha256':row['payload_sha256'],'extracted_file':str(target.relative_to(ROOT)),'review_status':'pending'})
    out=[{**r,**{k:v for k,v in old.get((r['event_id'],r['payload_sha256']),{}).items() if k in ['review_status','reason']}} for r in out]
    out.extend(r for r in prior if (r['event_id'],r['payload_sha256']) not in {(x['event_id'],x['payload_sha256']) for x in out})
    (ROOT/'training_data/source_review_queue.json').write_text(json.dumps(out,indent=2)+'\n');print('Reviewable payloads',len(out))

if __name__=='__main__':main()
