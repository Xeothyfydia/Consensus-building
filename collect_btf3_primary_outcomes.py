"""Download official judicial texts for label review only; never export to model inputs."""
import concurrent.futures,datetime as dt,hashlib,json,re,subprocess,urllib.parse,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3';CACHE=ROOT/'work/btf3/outcome_documents'
CASES={'24-856':'c3bb67ad','24-872':'cce974e6','24-7351':'d22bd1f1','25-1083':'c978742b','25-95':'f3d67bd2','24-1260':'f4e752d2','24-1046':'f1ed32cb','24-820':'df373a42'}
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'Consensus-building source verification research'})
 with urllib.request.urlopen(req,timeout=30) as f:return f.read()
def main():
 CACHE.mkdir(parents=True,exist_ok=True);index=ROOT/'work/btf3/SCOTUS_2025_outcome_index.html'
 if not index.exists():index.write_bytes(fetch('https://www.supremecourt.gov/opinions/slipopinion/25'))
 text=index.read_text();es=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));plan=[]
 for docket,prefix in CASES.items():
  tr=next(tr for tr in re.findall(r'<tr.*?</tr>',text,re.S) if re.search(r'>\s*'+re.escape(docket)+r'\s*</td>',tr))
  href=re.search(r"href=['\"]([^'\"]+\.pdf)['\"]",tr).group(1);url=urllib.parse.urljoin('https://www.supremecourt.gov',href);date=re.search(r'>(\d+/\d+/\d+)</td>',tr).group(1)
  e=next(e for e in es if e['question_id'].startswith(prefix));plan.append(dict(event_key=e['event_key'],docket=docket,url=url,decision_date=dt.datetime.strptime(date,'%m/%d/%y').date().isoformat()))
 def get(r):
  path=CACHE/(r['docket']+'.pdf');txt=path.with_suffix('.txt')
  try:
   if not path.exists():path.write_bytes(fetch(r['url']))
   body=path.read_bytes()
   if not body.startswith(b'%PDF'):raise ValueError('Expected PDF')
   subprocess.run(['pdftotext','-layout',str(path),str(txt)],check=True,capture_output=True)
   return dict(r,payload_sha256=hashlib.sha256(body).hexdigest(),payload_file=str(path.relative_to(ROOT)),reading_file=str(txt.relative_to(ROOT)),retrieved_at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='official_text_retrieved_for_manual_adjudication',forecast_input_forbidden=True)
  except Exception as exc:return dict(r,status='unavailable_not_adjudicated',error=type(exc).__name__,forecast_input_forbidden=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:records=list(pool.map(get,plan))
 (OUT/'primary_outcome_documents_DO_NOT_PROMPT.json').write_text(json.dumps(records,indent=2)+'\n');print('official texts',sum(r['status']=='official_text_retrieved_for_manual_adjudication' for r in records))
 for r in records:print(r['docket'],r['decision_date'],r['status'])
if __name__=='__main__':main()
