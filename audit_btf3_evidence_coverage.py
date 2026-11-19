"""Track event/checkpoint coverage and replacement debt without reading outcome values.
A quantitative coverage screen is not curator certification of narrative adequacy.
"""
import collections,json,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
def read(name):return json.loads((OUT/name).read_text())
def rows(name):return list(map(json.loads,(OUT/name).read_text().splitlines()))
def family(r):
 if r.get('source_dependence_group'):return r['source_dependence_group']
 host=(urllib.parse.urlsplit(r['url']).hostname or '').removeprefix('www.')
 if host in ['theprint.in','investing.com'] and ('Reuters' in r.get('summary','') or 'Reuters' in r.get('author','')):return 'reuters.com'
 if host in ['gna.org.gh','graphic.com.gh'] and ('Oppong' in r.get('summary','') or 'PFM' in r.get('summary','')):return 'ghana-pfm-sponsor-engagement'
 return host

def main():
 es=rows('selected_event_packets_REVIEW_ONLY.jsonl');facts=rows('reviewed_factual_notes.jsonl');opinions=rows('reviewed_opinions.jsonl');exclusions=read('source_exclusions.json');baseline={r['event_key']:r for r in read('EVIDENCE_REPLENISHMENT_BASELINE.json')['events']};packets=rows('checkpoint_packets_REVIEW_ONLY.jsonl');records=[]
 for e in es:
  key=e['event_key'];ff=[r for r in facts if r['event_key']==key];oo=[r for r in opinions if r['event_key']==key];xx=[r for r in exclusions if r['event_key']==key and r.get('replacement_required')];before=baseline[key];before_hashes=set(before['fact_source_hashes']+before['opinion_source_hashes']);after_hashes={r['payload_sha256'] for r in ff+oo};new=after_hashes-before_hashes;removed=before_hashes-after_hashes;new_notes=len({r['payload_sha256'] for r in ff}-set(before['fact_source_hashes']));new_opinion_hashes={r['payload_sha256'] for r in oo}-set(before['opinion_source_hashes']);checkpoints=[]
  # Give the same captured body one source-family identity in both facts and opinions.
  byhash={r['payload_sha256']:family(r) for r in oo+ff}
  for p in [p for p in packets if p['event_key']==key]:
   pf=p['reviewed_factual_notes'];po=p['expert_opinions']+p['public_or_stakeholder_opinions'];families={byhash[r['payload_sha256']] for r in pf+po};issues=[]
   if len({r['payload_sha256'] for r in pf})<2:issues.append('fewer_than_two_reviewed_factual_source_versions')
   if len(families)<2:issues.append('fewer_than_two_reviewed_source_families')
   if not p['expert_opinions']:issues.append('no_reviewed_expert_argument')
   if not p['public_or_stakeholder_opinions']:issues.append('no_reviewed_public_or_stakeholder_argument')
   excluded=bool(set(p['blocking_reasons'])&{'already_decided_by_checkpoint_quarantined','provisional_pre_checkpoint_decision_conflict','ambiguous_target_excluded','outcome_or_target_review_excluded'})
   checkpoints.append(dict(checkpoint_id=p['checkpoint_id'],information_cutoff_utc=p['information_cutoff_utc'],reviewed_factual_source_versions=len({r['payload_sha256'] for r in pf}),reviewed_source_families=len(families),expert_arguments=len(p['expert_opinions']),public_or_stakeholder_arguments=len(p['public_or_stakeholder_opinions']),coverage_screen_gaps=issues,minimum_coverage_screen_pass=not issues,excluded_for_timing_target_or_outcome_review=excluded,curator_narrative_adequacy_certified=False))
  status='not_affected_by_this_removal_pass'
  if xx:status='verified_new_sources_added_adequacy_still_pending' if new else 'replacement_gap_open'
  records.append(dict(event_key=key,question=e['question'],excluded_source_versions_this_pass=len(xx),previously_reviewed_sources_no_longer_admitted=sorted(removed),new_reviewed_source_versions=sorted(new),new_factual_source_reviews=new_notes,new_opinion_source_reviews=len(new_opinion_hashes),replacement_status=status,reviewed_facts=len(ff),reviewed_opinions=len(oo),checkpoint_coverage=checkpoints,training_ready=False))
 allcp=[p for r in records for p in r['checkpoint_coverage']];affected=[r for r in records if r['excluded_source_versions_this_pass']];summary=dict(events=len(es),reviewed_factual_notes=len(facts),events_with_reviewed_facts=sum(bool(r['reviewed_facts']) for r in records),reviewed_opinions=len(opinions),source_versions_excluded_this_pass=sum(r['excluded_source_versions_this_pass'] for r in affected),events_affected_by_source_exclusions=len(affected),affected_events_with_new_reviewed_sources=sum(bool(r['new_reviewed_source_versions']) for r in affected),affected_events_still_missing_new_source_replacements=sum(r['replacement_status']=='replacement_gap_open' for r in affected),previously_reviewed_sources_no_longer_admitted=sum(len(r['previously_reviewed_sources_no_longer_admitted']) for r in records),checkpoints_passing_minimum_coverage_screen=sum(p['minimum_coverage_screen_pass'] for p in allcp),nonquarantined_checkpoints_passing_minimum_coverage_screen=sum(p['minimum_coverage_screen_pass'] and not p['excluded_for_timing_target_or_outcome_review'] for p in allcp),minimum_screen_is_not_sufficiency_or_independence_certification=True,narrative_adequacy_certified_events=0,training_ready=False,audit_reads_outcome_values=False)
 (OUT/'evidence_coverage_by_event.json').write_text(json.dumps(records,indent=2)+'\n');(OUT/'EVIDENCE_COVERAGE_STATUS.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary,indent=2))
 for r in affected:
  if r['replacement_status']=='replacement_gap_open':print('OPEN REPLACEMENT GAP',r['event_key'],r['question'])
if __name__=='__main__':main()
