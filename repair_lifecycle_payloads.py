"""Recover exact historically recorded bytes into immutable cache; preserve old files."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3';CACHE=ROOT/'work/lifecycle_v3/repaired_payloads'
def main():
 existing=OUT/'archive_payload_repairs_DO_NOT_PROMPT.json'
 if existing.exists():
  for r in json.loads(existing.read_text()):assert hashlib.sha256((ROOT/r['payload_file']).read_bytes()).hexdigest()==r['payload_sha256']
  print('Existing exact-byte recovery verified');return
 from lifecycle_source_integrity import source_index,byte_hash
 h=[json.loads(s) for s in (OUT/'event_histories_DO_NOT_PROMPT.jsonl').read_text().splitlines()];r=next(s for e in h if e['event_key']=='metaculus:40695' for s in e['reviewed_evidence_timeline'] if s['source_id']=='S6d0e7b57c57a');index=source_index();records=index[r['payload_sha256']]
 original=next(q for q in records if q.get('original_url',q.get('url'))==r['url'] and q.get('capture_timestamp')==r['capture_timestamp']);valid=next(q for q in records if byte_hash(q['payload_file'])==r['payload_sha256']);CACHE.mkdir(exist_ok=True,parents=True);target=CACHE/(r['payload_sha256']+'.bin');shutil.copyfile(ROOT/valid['payload_file'],target)
 assert hashlib.sha256(target.read_bytes()).hexdigest()==r['payload_sha256']
 record=dict(event_id='metaculus:40695',original_url=r['url'],capture_timestamp=r['capture_timestamp'],archive_url=r['archive_url'],payload_sha256=r['payload_sha256'],payload_file=str(target.relative_to(ROOT)),legacy_payload_file=original['payload_file'],legacy_file_sha256_observed=byte_hash(original['payload_file']),recovered_from_file=valid['payload_file'],recovered_from_url=valid.get('original_url',valid.get('url')),method='Exact SHA-256 recovery from independently cached identical bytes; original retrieval metadata binds the original URL and capture. Original mutable cache file was not overwritten.',original_retrieval_metadata='data/historical_reconstruction/archive_records.json',forecast_input_forbidden=True)
 (OUT/'archive_payload_repairs_DO_NOT_PROMPT.json').write_text(json.dumps([record],indent=2)+'\n');print('Recovered exact historical payload:',r['payload_sha256'])
if __name__=='__main__':main()
