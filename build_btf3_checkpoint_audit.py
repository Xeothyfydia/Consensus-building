"""Construct time-filtered research checkpoints. No labels or raw provider prose enter inputs."""
import collections,datetime as dt,hashlib,json
from pathlib import Path
from assemble_btf3_opinions import norm,time
from btf3_payloads import readability_issues
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
def load(name,default):
 p=OUT/name;return json.loads(p.read_text()) if p.exists() else default
def rows(name):return list(map(json.loads,(OUT/name).read_text().splitlines()))
def source_time(r):return dt.datetime.strptime(r['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
def main():
 es=rows('selected_event_packets_REVIEW_ONLY.jsonl');q=load('reading_queue.json',[]);opinions=rows('reviewed_opinions.jsonl');exclusions=load('source_exclusions.json',[]);excluded={(r['event_key'],r['payload_sha256']) for r in exclusions};quarantine=load('temporal_quarantine.json',[]);facts=[];audit=[]
 for s in load('fact_review_specs.json',[]):
  r=next((r for r in q if (r['event_key'],r['payload_sha256'],r['original_url'])==(s['event_key'],s['payload_sha256'],s['url'])),None);errors=[]
  if r is None:errors.append('exact_archived_version_missing')
  elif (s['event_key'],s['payload_sha256']) in excluded:errors.append('source_excluded')
  else:
   b=(ROOT/r['payload_file']).read_bytes();text=(ROOT/r['reading_file']).read_text()
   if hashlib.sha256(b).hexdigest()!=s['payload_sha256']:errors.append('hash_mismatch')
   errors+=readability_issues(text)
   if any(norm(x) not in norm(text) for x in s['support_locators']):errors.append('support_locator_missing')
   if s['publication_date_claim']>source_time(r).date().isoformat():errors.append('publication_claim_after_capture')
  audit.append({'event_key':s['event_key'],'payload_sha256':s['payload_sha256'],'errors':errors})
  if errors:continue
  facts.append(dict(s,source_id='B'+s['payload_sha256'][:14],capture_timestamp=r['capture_timestamp'],archive_url='https://web.archive.org/web/'+r['capture_timestamp']+'/'+r['original_url']))
 packets=[]
 for e in es:
  for offset in [14,7,0]:
   cutoff=time(e['information_cutoff_utc'])-dt.timedelta(days=offset);key=e['event_key'];sources=[r for r in q if r['event_key']==key and source_time(r)<cutoff and (key,r['payload_sha256']) not in excluded and not readability_issues((ROOT/r['reading_file']).read_text())]
   hashes={s['payload_sha256'] for s in sources};ff=[f for f in facts if f['event_key']==key and f['payload_sha256'] in hashes];oo=[o for o in opinions if o['event_key']==key and o['payload_sha256'] in hashes]
   # Recompute dependence caps after filtering; retain original reason-quality weights.
   oo=[dict(o) for o in oo];totals=collections.Counter()
   for o in oo:totals[o['independence_group']]+=o['uncapped_weight']
   for o in oo:o['argument_priority_weight']=o['uncapped_weight']*min(1,3/totals[o['independence_group']]) if totals[o['independence_group']] else 0
   settled=any(x['event_key']==key and x.get('known_decisive_no_later_than_utc') and cutoff>=time(x['known_decisive_no_later_than_utc']) for x in quarantine)
   provisional=any(key+':tminus'+str(offset) in x.get('quarantine_checkpoint_ids',[]) for x in quarantine)
   blockers=['independent_label_adjudication_pending','first_decisive_signal_review_incomplete','timezone_review_pending','exact_numeric_human_consensus_missing','teacher_targets_missing']
   if offset:blockers.append('derived_checkpoint_target_and_premise_availability_not_verified')
   if not ff:blockers.append('no_reviewed_factual_notes')
   if not any(o['kind']=='expert' for o in oo):blockers.append('no_reviewed_expert_arguments')
   if len({o['independence_group'] for o in oo})<2:blockers.append('insufficient_reviewed_opinion_independence')
   if settled:blockers.append('already_decided_by_checkpoint_quarantined')
   if provisional:blockers.append('provisional_pre_checkpoint_decision_conflict')
   packets.append({'checkpoint_id':key+':tminus'+str(offset),'event_key':key,'correlation_cluster':e['correlation_cluster'],'question':e['question'],'resolution_criteria':e['resolution_criteria'],'information_cutoff_utc':cutoff.isoformat(),'days_before_provider_checkpoint':offset,'checkpoint_kind':'original_provider_reference' if offset==0 else 'derived_research_checkpoint_target_availability_pending','reviewed_factual_notes':ff,'expert_opinions':[o for o in oo if o['kind']=='expert'],'public_or_stakeholder_opinions':[o for o in oo if o['kind']=='public'],'human_consensus_probability':None,'provider_overview_withheld':True,'provider_overview_withholding_reason':'Overview is not independently claim-audited; the later provider overview cannot enter earlier checkpoints.','retrieved_readable_pre_cutoff_sources_not_all_reviewed':len(sources),'training_ready':False,'model_test_allowed':False,'blocking_reasons':blockers})
 (OUT/'reviewed_factual_notes.jsonl').write_text(''.join(json.dumps(f,ensure_ascii=False)+'\n' for f in facts));(OUT/'fact_review_audit.json').write_text(json.dumps(audit,indent=2)+'\n');(OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in packets));(OUT/'approved_training_export.jsonl').write_text('')
 summary={'selected_events':len(es),'research_checkpoint_packets':len(packets),'checkpoint_offsets_days':[14,7,0],'reviewed_factual_notes':len(facts),'rejected_fact_reviews':sum(bool(a['errors']) for a in audit),'checkpoints_with_reviewed_factual_notes':sum(bool(p['reviewed_factual_notes']) for p in packets),'checkpoints_with_expert_arguments':sum(bool(p['expert_opinions']) for p in packets),'checkpoints_with_public_or_stakeholder_arguments':sum(bool(p['public_or_stakeholder_opinions']) for p in packets),'known_decided_checkpoint_quarantines':sum('already_decided_by_checkpoint_quarantined' in p['blocking_reasons'] for p in packets),'approved_training_records':0,'outcome_values_read':False,'derived_checkpoints_are_not_validated_forecast_examples':True}
 (OUT/'CHECKPOINT_AUDIT_STATUS.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
