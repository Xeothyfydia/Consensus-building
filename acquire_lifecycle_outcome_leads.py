"""Fetch current official outcome documents into isolated audit cache, never prompts."""
import concurrent.futures,datetime as dt,hashlib,json,subprocess,urllib.request
from pathlib import Path
from extract_training_review_text import Text
from extract_lifecycle_reading_aids import decode_html
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3';CACHE=ROOT/'work/lifecycle_v3/outcomes'
URLS=[
'https://www.camera.it/leg19/824?anno=2026&commissione=01&giorno=24&mese=06&tipo=C',
'https://documenti.camera.it/leg19/dossier/testi/AC0469b.htm',
'https://documenti.camera.it/leg19/dossier/testi/AC0469_vol1.htm',
'https://documenti.camera.it/leg19/resoconti/commissioni/bollettini/pdf/2026/06/24/leg.19.bol0702.data20260624.com01.pdf',
]
def get(url):
 r=dict(source_url=url,retrieved_at=dt.datetime.now(dt.timezone.utc).isoformat(),forecast_input_forbidden=True,status='unreviewed')
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'ConsensusBuildingResearch/0.1'})
  with urllib.request.urlopen(req,timeout=22) as response:
   body=response.read(4*1024*1024+1);r['final_url']=response.url
  if len(body)>4*1024*1024:raise ValueError('Oversize')
  sha=hashlib.sha256(body).hexdigest();path=CACHE/(sha+'.bin');path.write_bytes(body);txt=CACHE/(sha+'.txt')
  if body.startswith(b'%PDF'):subprocess.run(['pdftotext','-layout',str(path),str(txt)],check=True,capture_output=True)
  else:
   parser=Text();parser.feed(decode_html(body));txt.write_text('\n'.join(parser.parts))
  r.update(payload_file=str(path.relative_to(ROOT)),reading_file=str(txt.relative_to(ROOT)),payload_sha256=sha)
 except Exception as exc:
  r.update(status='retrieval_failed',error=type(exc).__name__)
  import reconstruct_history as h
  archived=h.lookup(dict(event_id='outcome-audit-only',original_url=url,forecast_cutoff_utc='2026-11-18T16:00:00+00:00',discovery_origin='terminal_outcome_audit_NOT_forecast_evidence'))
  r['archive_fallback']=archived
  if archived.get('review_payload_file'):
   from btf3_payloads import decode_payload
   body=decode_payload((ROOT/archived['review_payload_file']).read_bytes(),archived.get('content_encoding'));txt=CACHE/(archived['payload_sha256']+'.txt')
   if body.startswith(b'%PDF'):
    pdf=CACHE/(archived['payload_sha256']+'.pdf');pdf.write_bytes(body);subprocess.run(['pdftotext','-layout',str(pdf),str(txt)],check=True,capture_output=True)
   else:
    parser=Text();parser.feed(decode_html(body));txt.write_text('\n'.join(parser.parts))
   r.update(status='archived_terminal_source_pending_review',payload_file=archived['review_payload_file'],reading_file=str(txt.relative_to(ROOT)),payload_sha256=archived['payload_sha256'])
 return r
if __name__=='__main__':
 CACHE.mkdir(exist_ok=True,parents=True)
 path=OUT/'outcome_followup_acquisition_DO_NOT_PROMPT.json'
 records=json.loads(path.read_text()) if path.exists() else []
 extra=OUT/'outcome_gap_source_urls_DO_NOT_PROMPT.json'
 urls=URLS+(json.loads(extra.read_text()) if extra.exists() else []);done={r['source_url'] for r in records}
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:records+=list(pool.map(get,[u for u in urls if u not in done]))
 (OUT/'outcome_followup_acquisition_DO_NOT_PROMPT.json').write_text(json.dumps(records,indent=2)+'\n')
 for r in records:print(r['status'],r['source_url'],r.get('reading_file'))
