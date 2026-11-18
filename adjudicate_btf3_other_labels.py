"""Three source-based label checks; outputs are forbidden forecasting inputs."""
import datetime as dt,hashlib,json,subprocess,urllib.request
from pathlib import Path
from extract_training_review_text import Text
from assemble_btf3_opinions import norm
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3';CACHE=ROOT/'work/btf3/outcome_documents'
SPECS=[('188b4bac',1,'https://www.boi.org.il/media/u05dn3yw/report-on-the-bank-of-israel-s-discussions-prior-to-deciding-on-the-interest-rate.pdf',['May 25, 2026','3.75'],'The bank announces a reduction to 3.75% at the specified May 25 meeting, below the 4% baseline.'),('c7840c6b',0,'https://www.senat.fr/dossier-legislatif/ppl25-304.html',['24 août 2026','25 août 2026'],'The complete official legislative history records promulgation and Journal Officiel publication in August, after the July 1 deadline. A Senate vote alone was not enactment.'),('98ece8d0',1,'https://www.scobserver.in/reports/sabarimala-reference-arguments-matrix/',['14 May','reserved judgement'],'The designated legal outlet records reservation by the nine-judge bench on May 14, satisfying the target without requiring delivery of the final judgment.')]
def main():
 CACHE.mkdir(parents=True,exist_ok=True);events=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));labels={r['event_key']:r['resolution'] for r in map(json.loads,(OUT/'outcomes_DO_NOT_PROMPT.jsonl').read_text().splitlines())};results=[]
 for prefix,value,url,locators,reason in SPECS:
  e=next(e for e in events if e['question_id'].startswith(prefix));path=CACHE/(prefix+('.pdf' if url.endswith('.pdf') else '.html'))
  if not path.exists():
   req=urllib.request.Request(url,headers={'User-Agent':'Consensus-building research source verification'})
   with urllib.request.urlopen(req,timeout=30) as f:path.write_bytes(f.read(4*1024*1024))
  b=path.read_bytes()
  if b.startswith(b'%PDF'):
   subprocess.run(['pdftotext','-layout',str(path),str(path.with_suffix('.txt'))],check=True,capture_output=True);body=path.with_suffix('.txt').read_text()
  else:
   p=Text();p.feed(b.decode(errors='replace'));body='\n'.join(p.parts);path.with_suffix('.txt').write_text(body)
  if not all(norm(x) in norm(body) for x in locators):raise ValueError('Missing outcome support '+prefix)
  results.append(dict(event_key=e['event_key'],source_url=url,payload_sha256=hashlib.sha256(b).hexdigest(),payload_file=str(path.relative_to(ROOT)),criteria_sha256=hashlib.sha256(e['resolution_criteria'].encode()).hexdigest(),adjudicated_label=value,provider_label=labels[e['event_key']],agrees_with_provider=value==labels[e['event_key']],reason=reason,support_locators=locators,adjudication_status='source_verified_by_curator',reviewer='AI-assisted source adjudication; no independent human certification claimed',forecast_input_forbidden=True))
 (OUT/'other_label_adjudications_DO_NOT_PROMPT.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
 path=OUT/'label_adjudication_status.json';old=json.loads(path.read_text());merged={r['event_key']:r for r in old}
 for r in results:merged[r['event_key']]={k:r[k] for k in ['event_key','criteria_sha256','adjudication_status']}
 path.write_text(json.dumps(list(merged.values()),indent=2)+'\n');print('Additional source-verified labels',len(results))
if __name__=='__main__':main()
