"""Fail-closed corpus audit. This script never reads outcome values or runs models."""
import collections,datetime as dt,gzip,hashlib,json,re
from btf3_payloads import decode_payload,readability_issues
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
def timestamp(s):
 x=dt.datetime.fromisoformat(s.replace('Z','+00:00'));return x.replace(tzinfo=dt.timezone.utc) if x.tzinfo is None else x.astimezone(dt.timezone.utc)
def capture_time(s):return dt.datetime.strptime(s,'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
def inspect_source(r,cutoff):
 issues=[];p=ROOT/r['payload_file'];reading=ROOT/r['reading_file'];dates=[]
 if not p.exists():issues.append('missing_payload');body=b''
 else:
  body=p.read_bytes()
  if hashlib.sha256(body).hexdigest()!=r['payload_sha256']:issues.append('payload_hash_mismatch')
 try:
  capture=capture_time(r['capture_timestamp'])
  if capture>=cutoff:issues.append('capture_not_strictly_before_checkpoint')
 except (ValueError,TypeError):issues.append('invalid_capture_timestamp');capture=None
 if not reading.exists():issues.append('missing_reading_aid')
 else:
  text=reading.read_text(errors='replace')
  issues.extend(readability_issues(text))
 try:body=decode_payload(body,r.get('content_encoding'))
 except (OSError,ValueError,ImportError):issues.append('payload_decode_error');body=b''
 # Metadata is a hint, never a certified publication date; related-article dates can occur.
 html=body.decode(errors='replace')
 for value in re.findall(r'''(?i)["'](?:datePublished|dateModified|article:published_time|article:modified_time)["']\s*(?::|\s+content\s*=)\s*["']([^"']+)''',html):
  if value not in dates:dates.append(value)
  if re.match(r'20\d\d-\d\d-\d\d',value) and capture and value[:10]>capture.date().isoformat():issues.append('metadata_after_capture_requires_main_article_review')
 return {'event_key':r['event_key'],'url':r['original_url'],'payload_sha256':r['payload_sha256'],'capture_timestamp':r['capture_timestamp'],'integrity_capture_and_readability_checks_pass':not issues,'issues':sorted(set(issues)),'page_date_metadata_candidates':dates[:12],'publication_date_independently_reviewed':False,'metadata_is_not_main_article_date_certification':True}

def main():
 events=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));queue=json.loads((OUT/'reading_queue.json').read_text());opinions=list(map(json.loads,(OUT/'reviewed_opinions.jsonl').read_text().splitlines()));quarantines=json.loads((OUT/'temporal_quarantine.json').read_text()) if (OUT/'temporal_quarantine.json').exists() else []
 byid={e['event_key']:e for e in events};sources=[inspect_source(r,timestamp(byid[r['event_key']]['information_cutoff_utc'])) for r in queue]
 label_status={r['event_key']:r for r in json.loads((OUT/'label_adjudication_status.json').read_text())} if (OUT/'label_adjudication_status.json').exists() else {}
 target_excluded={r['event_key'] for r in json.loads((OUT/'event_target_exclusions.json').read_text())} if (OUT/'event_target_exclusions.json').exists() else set()
 review_excluded={r['event_key'] for r in json.loads((OUT/'outcome_review_exclusions.json').read_text())} if (OUT/'outcome_review_exclusions.json').exists() else set()
 report=[]
 for e in events:
  key=e['event_key'];ss=[s for s in sources if s['event_key']==key];oo=[s for s in opinions if s['event_key']==key];reasons=['curator_narrative_coverage_review_incomplete','first_decisive_signal_audit_incomplete','provider_overview_claim_audit_incomplete','checkpoint_timezone_assumed_utc','exact_target_numeric_human_consensus_missing','only_one_original_checkpoint','teacher_forecast_and_cited_revision_targets_missing']
  label=label_status.get(key,{})
  if label.get('adjudication_status')!='source_verified_by_curator' or label.get('criteria_sha256')!=hashlib.sha256(e['resolution_criteria'].encode()).hexdigest():reasons.append('independent_outcome_adjudication_missing')
  if key in target_excluded:reasons.append('ambiguous_event_target_excluded')
  if key in review_excluded:reasons.append('outcome_or_target_review_excluded')
  if not ss:reasons.append('no_retrieved_source_capture')
  if any(s['issues'] for s in ss):reasons.append('source_integrity_or_content_review_issue')
  if not any(s['kind']=='expert' for s in oo):reasons.append('expert_arguments_not_reviewed')
  if not any(s['kind']=='public' for s in oo):reasons.append('public_or_stakeholder_arguments_not_reviewed')
  if len({s['independence_group'] for s in oo})<2:reasons.append('fewer_than_two_reviewed_source_groups')
  if any(q['event_key']==key for q in quarantines):reasons.append('temporal_or_target_quarantine')
  report.append({'event_key':key,'question':e['question'],'cutoff':e['information_cutoff_utc'],'retrieved_captures':len(ss),'reviewed_opinions':len(oo),'reviewed_independence_groups':len({s['independence_group'] for s in oo}),'training_ready':False,'blocking_reasons':reasons})
 counts=collections.Counter(x for r in report for x in r['blocking_reasons'])
 summary={'events_audited':len(events),'source_versions_excluded_by_curator':len(json.loads((OUT/'source_exclusions.json').read_text())),'source_captures_audited':len(sources),'unique_source_payload_hashes':len({s['payload_sha256'] for s in sources}),'source_captures_passing_integrity_capture_and_readability_checks':sum(s['integrity_capture_and_readability_checks_pass'] for s in sources),'payload_hash_failures':sum('payload_hash_mismatch' in s['issues'] for s in sources),'late_or_invalid_captures':sum(any(x in s['issues'] for x in ['capture_not_strictly_before_checkpoint','invalid_capture_timestamp']) for s in sources),'short_or_unreadable_sources':sum(any('reading_aid' in x or 'unreadable' in x for x in s['issues']) for s in sources),'events_with_retrieved_captures':sum(r['retrieved_captures']>0 for r in report),'reviewed_opinions':len(opinions),'events_with_expert_arguments':len({s['event_key'] for s in opinions if s['kind']=='expert'}),'events_with_public_or_stakeholder_arguments':len({s['event_key'] for s in opinions if s['kind']=='public'}),'blocking_reason_event_counts':dict(counts),'source_verified_label_events':len(label_status),'dated_crowd_proxy_events':len(json.loads((OUT/'verified_crowd_proxies.json').read_text())) if (OUT/'verified_crowd_proxies.json').exists() else 0,'approved_training_events':0,'audit_reads_outcome_values':False,'no_inference_requests_or_spending':True,'status':'NOT_READY','caution':'Passing byte integrity and capture checks does not certify truth, relevance, exact publication date, or independence.'}
 (OUT/'source_integrity_audit.json').write_text(json.dumps(sources,indent=2)+'\n');(OUT/'readiness_by_event.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in report));(OUT/'READINESS_AUDIT.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
