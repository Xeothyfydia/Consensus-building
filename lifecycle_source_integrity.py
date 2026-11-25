"""Resolve stored archive provenance across frozen branches without trusting summaries."""
import functools,hashlib,json
from pathlib import Path
from build_lifecycle_dataset import capture,time
ROOT=Path(__file__).resolve().parent
REGISTRIES=['training_data/lifecycle_v3/archive_payload_repairs_DO_NOT_PROMPT.json','data/acquisition/targeted_second_pass.json',
 'training_data/btf3/reading_queue.json','training_data/lifecycle_v3/reading_queue_DO_NOT_PROMPT.json',
 'training_data/archive_acquisition.json','training_data/late_archive_acquisition.json',
 'training_data/perspective_archive_acquisition.json','training_data/perspective_gap_acquisition.json',
 'training_data/public_archive_acquisition.json','training_data/expansion/archive_acquisition.json',
 'data/historical_reconstruction/archive_records.json','data/historical_reconstruction/alternative_archive_records.json',
 'data/social_reconstruction/archive_records.json']
def walk(v):
 if isinstance(v,dict):
  if v.get('payload_sha256'):yield v
  for x in v.values():yield from walk(x)
 elif isinstance(v,list):
  for x in v:yield from walk(x)
@functools.lru_cache(maxsize=1)
def source_index():
 index={}
 for name in REGISTRIES:
  path=ROOT/name
  if not path.exists():continue
  for r in walk(json.loads(path.read_text(encoding='utf-8'))):
   file=r.get('payload_file') or r.get('review_payload_file')
   if file:index.setdefault(r['payload_sha256'],[]).append(dict(r,payload_file=file))
 return index
@functools.lru_cache(maxsize=2048)
def byte_hash(file):return hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
def inspect_source(r,cutoff=None):
 errors=[];sha=r.get('payload_sha256');url=r.get('url',r.get('original_url'));c=r.get('capture_timestamp');matches=[]
 for q in source_index().get(sha,[]):
  qc=q.get('payload_capture_timestamp',q.get('capture_timestamp'));qu=q.get('url',q.get('original_url'))
  if qc==c and qu==url:matches.append(q)
 if not matches:errors.append('archive_capture_provenance_unbound')
 else:
  q=matches[0]
  try:
   if byte_hash(q['payload_file'])!=sha:errors.append('archive_payload_hash_mismatch')
  except OSError:errors.append('archive_payload_missing')
 try:
  captured=capture(r)
  if cutoff and captured>=time(cutoff):errors.append('source_capture_not_before_checkpoint')
 except (ValueError,KeyError,TypeError):errors.append('source_capture_invalid')
 return dict(source_id=r.get('source_id'),payload_sha256=sha,issues=errors,verified_payload_file=matches[0]['payload_file'] if matches else None)
def verify_consensus(r,p):
 errors=[];proof=inspect_source(dict(r,url=r.get('source_url')),p['information_cutoff_utc']);errors+=proof['issues']
 if r.get('consensus_type') not in ['expert_consensus','crowd_proxy','market_proxy']:errors.append('consensus_type_missing')
 if r.get('criteria_sha256')!=hashlib.sha256(p['resolution_criteria'].encode()).hexdigest():errors.append('consensus_target_criteria_mismatch')
 reading=r.get('reading_file');locators=r.get('support_locators',[])
 if not reading or not locators:errors.append('consensus_numeric_source_support_missing')
 else:
  try:
   text=' '.join((ROOT/reading).read_text(encoding='utf-8').split())
   if not all(' '.join(x.split()) in text for x in locators):errors.append('consensus_numeric_source_support_missing')
  except OSError:errors.append('consensus_reading_file_missing')
 if not r.get('reviewer') or not r.get('target_match_rationale'):errors.append('consensus_semantic_review_missing')
 return errors
