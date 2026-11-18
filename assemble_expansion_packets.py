"""Offline assembly of capture-bound summaries and analyst arguments.
No web requests, outcome values, model calls or training promotion.
"""
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import unicodedata
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def stamp(s):return dt.datetime.fromisoformat(s).strftime('%Y%m%d%H%M%S')
def write(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

def verify_review(spec,record):
 errors=[];path=ROOT/record['payload_file']
 if not re.fullmatch(r'\d{14}',record['capture_timestamp']):errors.append('invalid capture timestamp')
 if not path.exists():return ['local payload missing']
 if hashlib.sha256(path.read_bytes()).hexdigest()!=spec['reviewed_payload_sha256']:errors.append('payload hash mismatch')
 if record['capture_timestamp']!=spec['reviewed_capture_timestamp']:errors.append('capture mismatch')
 textpath=ROOT/record['extracted_file']
 if not textpath.exists():return errors+['local extracted text missing']
 txt=norm(textpath.read_text())
 if any(norm(s) not in txt for s in spec['locators']):errors.append('support locator not found')
 if spec.get('publication_date') and spec['publication_date'].replace('-','')>record['capture_timestamp'][:8]:errors.append('stated publication after capture')
 return errors


def main():
 queue=json.loads((OUT/'source_review_queue.json').read_text())
 specs=json.loads((OUT/'source_review_specs.json').read_text());reviews=[];audit=[]
 for spec in specs:
  record=next((r for r in queue if r['url']==spec['url'] and r['payload_sha256']==spec['reviewed_payload_sha256']),None)
  errors=verify_review(spec,record) if record else ['reviewed payload not indexed']
  audit.append({'url':spec['url'],'reviewed_payload_sha256':spec['reviewed_payload_sha256'],'validation_errors':errors,'numeric_forecast_review':spec.get('numeric_forecast_review'),'reviewer_kind':'AI-assisted curator, not independent human certification'})
  if errors:continue
  limits=spec['limits'][:]
  if spec.get('numeric_forecast_review'):
   limits=[s.replace('its 4% number','its numerical estimate') for s in limits]
  reviews.append({'source_id':'E'+spec['reviewed_payload_sha256'][:14],'event_key':record['event_key'],'original_url':record['url'],'archive_url':'https://web.archive.org/web/'+record['capture_timestamp']+'/'+record['url'],'capture_timestamp':record['capture_timestamp'],'payload_sha256':record['payload_sha256'],'publication_date':spec.get('publication_date'),'source_class':spec['source_class'],'author':spec['author'],'expertise_evidence':spec.get('expertise','Authorship/role supported by cited page; no additional credentials asserted.'),'priority_hint':spec.get('priority_hint',2 if spec['source_class']=='analyst' else None),'independence_group':spec['group'],'summary':spec['summary'],'published_reasons':spec['reasons'],'limitations':limits,'support_locators':spec['locators'],'poll_vote_shares_percent':spec.get('poll_vote_shares'),'reported_exact_target_probability':None,'review_status':'capture_bound_paraphrase_reviewed','independent_human_review':False,'training_approved':False})
 (OUT/'reviewed_evidence.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in reviews))
 write(OUT/'source_review_audit_DO_NOT_PROMPT.json',audit)
 notes_path=OUT/'unadmitted_payload_notes.json'
 previous_notes=json.loads(notes_path.read_text()) if notes_path.exists() else []
 notes_by_key={(r['url'],r['payload_sha256']):r['reason'] for r in previous_notes}
 admitted={(r['original_url'],r['payload_sha256']) for r in reviews};notes=[]
 for record in queue:
  key=(record['url'],record['payload_sha256'])
  if key in admitted:continue
  reason=notes_by_key.get(key,'Main-body content, historical version or target relevance not yet reviewed; excluded.')
  if 'imf.org/en/news/articles/2026/06/09/' in record['url']:reason='Archived page provides a heading and loading placeholders; substantive consultation text was not recovered.'
  notes.append({'event_key':record['event_key'],'url':record['url'],'payload_sha256':record['payload_sha256'],'reason':reason,'admitted':False})
 write(notes_path,notes)

 events=list(map(json.loads,(OUT/'independent_event_candidates.jsonl').read_text().splitlines()))
 bykey={r['event_key']:r for r in events}
 stubs=list(map(json.loads,(OUT/'checkpoint_research_stubs.jsonl').read_text().splitlines()))
 direct=json.loads((OUT/'direct_platform_candidates_DO_NOT_PROMPT.json').read_text())['candidates']
 for r in direct:
  cutoff='2026-10-01T00:00:00+00:00' if 'FRANCE' in r['event_key'] else '2026-09-01T00:00:00+00:00'
  bykey[r['event_key']]={'event_key':r['event_key'],'question':r['question'],'proposed_family':r['family'],'preserved_reserve_partition':'unassigned_direct_research','cross_partition_family_review_required':True}
  # Whitelist question/rules: never copy direct discovery outcome or settlement fields.
  stubs.append({'event_key':r['event_key'],'question':r['question'],'rules':r['rules_primary'],'information_cutoff_utc':cutoff,'round':cutoff[:10],'dated_market_value':None,'market_value_observed_at':None})
 screens={r['event_key']:r for r in json.loads((OUT/'timing_screen_AUDIT_ONLY.json').read_text())}
 quarantines={
 'kalshi:KXBULGARIAPRES-26NOV15-IYOT':'Provider resolution timing conflicts with corroborating runoff date.',
 'kalshi:KXFLPROPERTYTAX-26NOV03':'Pinned and live ballot titles differ; legislative identity remains unverified.',
 'kalshi:KXBOLOJANOUT-26JUL-OCT01':'Archived May government-collapse analysis predates contract observation; exact tenure/window interpretation requires adjudication.'}
 packets=[];coverage=[];narratives=OUT/'event_narratives';narratives.mkdir(exist_ok=True)
 for stub in stubs:
  key=stub['event_key'];event=bykey[key];cutoff=stub['information_cutoff_utc'];bound=screens.get(key,{}).get('conservative_exclusion_from_utc')
  excluded=bool(bound and dt.datetime.fromisoformat(cutoff)>=dt.datetime.fromisoformat(bound))
  sources=[r for r in reviews if r['event_key']==key and r['capture_timestamp']<stamp(cutoff)]
  facts=[r for r in sources if r['source_class']=='fact'];arguments=[r for r in sources if r['source_class']=='analyst']
  public=[r for r in sources if r['source_class']=='public']
  substantive=bool(facts and arguments)
  gaps=[]
  if not facts:gaps.append('No reviewed archived factual source.')
  if not arguments:gaps.append('No reviewed archived published analyst argument.')
  if len({r['independence_group'] for r in sources})<2:gaps.append('Fewer than two independent publisher/research groups.')
  if stub['dated_market_value'] is None:gaps.append('No dated historical consensus probability.')
  if excluded:gaps.append('Checkpoint is at or after conservative exclusion day.')
  if key in quarantines:gaps.append(quarantines[key])
  if event.get('cross_partition_family_review_required'):gaps.append('Resolve related-family cross-partition assignment.')
  gaps+=['First decisive public signal and exact outcome require independent review.','Current source coverage may omit important opposing arguments.']
  packets.append({'packet_id':key+'@'+cutoff[:10],'event_key':key,'question':stub['question'],'rules':stub['rules'],'information_cutoff_utc':cutoff,'family':event['proposed_family'],'preserved_partition':event['preserved_reserve_partition'],'dated_crowd_proxy':{'value_as_recorded':stub['dated_market_value'],'observed_at':stub['market_value_observed_at'],'expert_consensus_probability':None,'human_only_participation_verified':False},'factual_evidence':facts,'published_analyst_arguments':arguments,'public_commentary':public,'coverage_has_fact_and_argument':substantive,'conservative_timing_screen':'excluded' if excluded else 'earlier_than_bound_not_certified' if bound else 'pending','target_quarantine':key in quarantines,'generation_allowed':False,'training_ready':False,'evaluation_ready':False,'gaps':gaps,'reasoning_kind':'Published brief arguments and curator paraphrases, not private thought processes.'})
 for key,event in bykey.items():
  ps=[p for p in packets if p['event_key']==key];safe=[p for p in ps if p['conservative_timing_screen']!='excluded'];src=[r for r in reviews if r['event_key']==key]
  row={'event_key':key,'question':event['question'],'family':event['proposed_family'],'checkpoints':len(ps),'reviewed_sources':len(src),'factual_sources':sum(r['source_class']=='fact' for r in src),'analyst_argument_sources':sum(r['source_class']=='analyst' for r in src),'public_commentary_sources':sum(r['source_class']=='public' for r in src),'source_groups':len({r['independence_group'] for r in src}),'checkpoints_with_facts_and_arguments_before_conservative_bound':sum(p['coverage_has_fact_and_argument'] for p in safe),'target_quarantine':quarantines.get(key),'generation_allowed':False,'training_ready':False}
  coverage.append(row)
  text=['# '+event['question'],'','Research assembly only. Historical capture and exact source version are bound below. No packet is approved for inference, training or evaluation.','']
  for p in ps:
   text+=['## Cutoff '+p['information_cutoff_utc'],'','Timing screen: '+p['conservative_timing_screen']+'.','']
   for label,field in [('Facts','factual_evidence'),('Published arguments','published_analyst_arguments'),('Public/advocacy commentary','public_commentary')]:
    text+=['### '+label,'']
    if not p[field]:text+=['No reviewed source available.','']
    for r in p[field]:
     text += ['- ['+r['source_id']+']('+r['archive_url']+') — '+r['summary']]
     for reason in r['published_reasons']:text+=['  - Published reason: '+reason]
     text+=['  - Limits: '+' '.join(r['limitations'])]
    text+=['']
   text+=['Gaps: '+' '.join(p['gaps']),'']
  filename=hashlib.sha256(key.encode()).hexdigest()[:14]+'.md';(narratives/filename).write_text('\n'.join(text).rstrip()+'\n');row['narrative_file']=str((narratives/filename).relative_to(ROOT))
 (OUT/'evidence_packets_REVIEW_ONLY.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in packets))
 write(OUT/'evidence_coverage.json',coverage)
 acq=json.loads((OUT/'archive_acquisition.json').read_text())
 report={'events':len(coverage),'checkpoint_packets':len(packets),'reviewed_sources':len(reviews),'review_specifications_rejected':sum(bool(a['validation_errors']) for a in audit),'retrieved_payload_records':len(queue),'unique_retrieved_payload_hashes':len({r['payload_sha256'] for r in queue}),'archive_lookup_records':len(acq),'lookup_status_counts':dict(collections.Counter(r['status'] for r in acq)),'events_with_any_reviewed_source':sum(r['reviewed_sources']>0 for r in coverage),'events_with_facts_and_analyst_arguments_at_some_prebound_checkpoint':sum(r['checkpoints_with_facts_and_arguments_before_conservative_bound']>0 for r in coverage),'events_with_no_reviewed_source':[r['event_key'] for r in coverage if not r['reviewed_sources']],'timing_excluded_checkpoint_packets':sum(p['conservative_timing_screen']=='excluded' for p in packets),'events_with_target_quarantine':len(quarantines),'approved_training_records':0,'generation_allowed':0,'outcome_values_read_by_assembler':False,'external_requests_by_assembler':0,'cost_usd':0,'status':'Partial research corpus; gaps explicitly retained. Do not train or claim complete evidence coverage.'}
 write(OUT/'EVIDENCE_ASSEMBLY_STATUS.json',report);print(json.dumps(report,indent=2))
if __name__=='__main__':main()
