"""Source-bind forecast-period starts; retain earlier news and legal history as background."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'training_data';OUT=DATA/'lifecycle_v3'
def rows(path):return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
def main():
 proofs={}
 for name,field in [('btf3/selected_event_packets_REVIEW_ONLY.jsonl','information_cutoff_utc'),('checkpoints.jsonl','information_cutoff_utc'),('expansion/checkpoint_research_stubs.jsonl','information_cutoff_utc')]:
  p=DATA/name;sha=hashlib.sha256(p.read_bytes()).hexdigest()
  for r in rows(p):
   key=r['event_key'];value=r[field]
   if key not in proofs or value<proofs[key]['forecast_start_utc']:
    proofs[key]=dict(event_key=key,forecast_start_utc=value,source_path=str(p.relative_to(ROOT)),source_payload_sha256=sha,evidence_field=field,anchor_type='earliest_recovered_benchmark_question_reference',source_date_is_independent_publication_proof=False,question_wording_at_earlier_market_open_verified=False,timezone_assumed_utc=key.startswith('btf3:'),forecast_input_forbidden=True)
 # Primary post metadata establishes earlier publication dates, without claiming an unchanged question version.
 p=ROOT/'data/acquisition/metaculus_authenticated_records.json';sha=hashlib.sha256(p.read_bytes()).hexdigest()
 for r in json.loads(p.read_text()):
  key='metaculus:'+str(r.get('event_id'));published=r.get('published_at')
  if key in proofs and published and published<proofs[key]['forecast_start_utc']:
   proofs[key].update(forecast_start_utc=published,source_path=str(p.relative_to(ROOT)),source_payload_sha256=sha,evidence_field='published_at',anchor_type='primary_platform_post_publication',source_date_is_independent_publication_proof=True,timezone_assumed_utc=False,source_row_event_id=r['event_id'])
 p=DATA/'expansion/direct_platform_candidates_DO_NOT_PROMPT.json';sha=hashlib.sha256(p.read_bytes()).hexdigest()
 for r in json.loads(p.read_text())['candidates']:proofs[r['event_key']]=dict(event_key=r['event_key'],forecast_start_utc=r['open_time'],source_path=str(p.relative_to(ROOT)),source_payload_sha256=sha,evidence_field='open_time',anchor_type='direct_platform_open_time',source_date_is_independent_publication_proof=True,question_wording_at_earlier_market_open_verified=False,timezone_assumed_utc=False,forecast_input_forbidden=True)
 (OUT/'forecast_episode_anchors_DO_NOT_PROMPT.json').write_text(json.dumps(list(proofs.values()),indent=2)+'\n');print('Source-bound forecasting anchors:',len(proofs))
def validate_anchor(r):
 path=ROOT/r['source_path']
 if hashlib.sha256(path.read_bytes()).hexdigest()!=r['source_payload_sha256']:raise ValueError('Forecast anchor source changed')
 if path.suffix=='.jsonl':items=rows(path)
 else:
  value=json.loads(path.read_text());items=value['candidates'] if isinstance(value,dict) and 'candidates' in value else value
 candidates=[q for q in items if q.get('event_key')==r['event_key'] or 'metaculus:'+str(q.get('event_id'))==r['event_key']]
 if not any(q.get(r['evidence_field'])==r['forecast_start_utc'] for q in candidates):raise ValueError('Forecast anchor date not bound to source row')
if __name__=='__main__':main()
