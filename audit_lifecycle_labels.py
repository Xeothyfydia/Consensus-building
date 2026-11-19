"""Recheck outcome identities, exact criteria and cached proof bytes, never prompt content."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'training_data';OUT=DATA/'lifecycle_v3'
def main():
 histories=[json.loads(s) for s in (OUT/'event_histories_DO_NOT_PROMPT.jsonl').read_text().splitlines()];questions={json.loads(s)['event_key']:json.loads(s) for s in (OUT/'active_questions_REVIEW_ONLY.jsonl').read_text().splitlines()};metadata=[]
 for f in ['btf3/primary_outcome_documents_DO_NOT_PROMPT.json','btf3/remaining_outcome_acquisition_DO_NOT_PROMPT.json','btf3/followup_outcome_acquisition_DO_NOT_PROMPT.json','btf3/round2_outcome_acquisition_DO_NOT_PROMPT.json','lifecycle_v3/outcome_followup_acquisition_DO_NOT_PROMPT.json','lifecycle_v3/focus_outcome_acquisition_DO_NOT_PROMPT.json']:
  if not (DATA/f).exists():continue
  metadata+=json.loads((DATA/f).read_text())
 checks=[]
 for h in histories:
  if not h['source_verified_label']:continue
  r=h['terminal_resolution_audit'];errors=[]
  if isinstance(r.get('adjudicated_label'),bool) or r.get('adjudicated_label') not in (0,1):errors.append('label_not_binary')
  if hashlib.sha256(questions[h['event_key']]['resolution_criteria'].encode()).hexdigest()!=r['criteria_sha256']:errors.append('label_criteria_mismatch')
  proof=r.get('supporting_sources') or [r];artifacts=[]
  for s in proof:
   candidates=[m for m in metadata if m.get('payload_sha256')==s['payload_sha256']]
   item=next((m for m in candidates if m.get('payload_file')),None)
   file=s.get('payload_file') or (item or {}).get('payload_file');reading=s.get('reading_file') or (item or {}).get('reading_file')
   if not file or not (ROOT/file).exists():errors.append('label_payload_missing');continue
   artifacts.append(dict(payload_file=file,payload_sha256=s['payload_sha256']))
   if hashlib.sha256((ROOT/file).read_bytes()).hexdigest()!=s['payload_sha256']:errors.append('label_payload_hash_mismatch')
   locators=s.get('support_locators',r.get('support_locators',[]))
   from btf3_payloads import decode_payload
   from extract_lifecycle_reading_aids import decode_html,html_reading
   body=decode_payload((ROOT/file).read_bytes(),(item or {}).get('content_encoding'));cache=ROOT/'work/lifecycle_v3/label_reading';cache.mkdir(exist_ok=True,parents=True);target=cache/(s['payload_sha256']+'.txt')
   if body.startswith(b'%PDF'):
    pdf=cache/(s['payload_sha256']+'.pdf');pdf.write_bytes(body);subprocess.run(['pdftotext','-layout',str(pdf),str(target)],check=True,capture_output=True)
   else:
    try:decoded=json.dumps(json.loads(body),ensure_ascii=False)
    except (ValueError,UnicodeDecodeError):decoded=html_reading(decode_html(body))[1]
    target.write_text(decoded)
   text=' '.join(target.read_text().split()).casefold()
   if not locators or not all(' '.join(x.split()).casefold() in text for x in locators):errors.append('label_support_locator_missing')
  checks.append(dict(label_record_sha256=hashlib.sha256(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),proof_artifacts=artifacts,event_key=h['event_key'],criteria_sha256=r['criteria_sha256'],proof_sources=len(proof),checks_pass=not errors,issues=sorted(set(errors))))
 (OUT/'release_label_integrity_DO_NOT_PROMPT.json').write_text(json.dumps(checks,indent=2)+'\n');print('Outcome proofs checked:',len(checks),'failures:',sum(not r['checks_pass'] for r in checks));return checks
if __name__=='__main__':raise SystemExit(int(any(not r['checks_pass'] for r in main())))
