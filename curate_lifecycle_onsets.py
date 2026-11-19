"""Source-supported operational episode starts, distinct from older precursor history."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'training_data';OUT=DATA/'lifecycle_v3'
SPECS=[
('c28c7171','2026-02-12','bills/4080','First formal Commons introduction of the specified bill.',['1st reading','12 February 2026']),
('84107460','2026-02-25','bills/4083','First formal Commons introduction of the specified bill.',['1st reading','25 February 2026']),
('c7840c6b','2025-11-18','ppl25-304','Formal filing of the specified French social-media bill, not later Senate passage.',['déposé','18 novembre 2025']),
('9cad0ef3','2025-03-11','ppl24-661','Formal filing of the specified assisted-dying bill.',['déposé','11 mars 2025']),
('c8c21aa2','2025-11-27','file-market-stability','Public Commission announcement of the targeted ETS2 reserve revision.',['27 November 2025','Commission']),
('875db6ec','2025-06-17','defence-industry-council-agrees','Commission adoption of the Defence Readiness Omnibus proposals.',['17 June 2025','Commission'])]
def main():
 queue=json.loads((OUT/'reading_queue_DO_NOT_PROMPT.json').read_text());queue += [dict(r,url=r['original_url']) for r in json.loads((DATA/'btf3/reading_queue.json').read_text())];reviews=[]
 for prefix,day,url,definition,locators in SPECS:
  r=next(r for r in queue if r['event_key'].startswith('btf3:'+prefix) and url in r['url']);text=' '.join((ROOT/r['reading_file']).read_text().split()).casefold();assert all(x.casefold() in text for x in locators)
  assert hashlib.sha256((ROOT/r['payload_file']).read_bytes()).hexdigest()==r['payload_sha256']
  reviews.append(dict(event_key=r['event_key'],episode_start_date=day,episode_start_definition=definition,source_url=r['url'],capture_timestamp=r['capture_timestamp'],payload_file=r['payload_file'],payload_sha256=r['payload_sha256'],reading_file=r['reading_file'],support_locators=locators,event_onset_verified_for_this_operational_definition=True,original_question_available_at_onset_verified=False,full_history_coverage_certified=False,reviewer='AI-assisted source curator',forecast_input_forbidden=True))
 (OUT/'onset_reviews_DO_NOT_PROMPT.json').write_text(json.dumps(reviews,indent=2,ensure_ascii=False)+'\n');print('Source-supported episode-start anchors:',len(reviews))
if __name__=='__main__':main()
