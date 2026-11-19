"""Audit-only chronology and honest phase coverage, separated from teacher packets."""
import collections,datetime as dt,json
from pathlib import Path
from build_lifecycle_dataset import time,capture
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3'
def rows(n):return [json.loads(s) for s in (OUT/n).read_text().splitlines() if s.strip()]
def main():
 histories=rows('event_histories_DO_NOT_PROMPT.jsonl');gaps=[];lines=['# Event histories — audit only, never model input','', 'Terminal outcomes, hindsight-selected windows and source gaps are deliberately isolated here. These are partial chronologies, not certified complete narratives.','']
 for h in histories:
  lines+=['## '+h['event_key'],'',h['question'],'',f"Proposed episode start: {h['history_start_proposal_utc'] or 'not established'}. Collection end (exclusive): {h['history_collection_end_exclusive_utc']}. Start independently anchored: {h['event_onset_verified']}.",'']
  counts=collections.Counter();start=time(h['history_start_proposal_utc']) if h['history_start_proposal_utc'] else None;end=time(h['history_collection_end_exclusive_utc']);versions=set()
  for r in h['reviewed_evidence_timeline']:
   available=capture(r)
   if start and start<=available<end:
    fraction=(available-start)/(end-start);phase='early' if fraction<1/3 else 'middle' if fraction<2/3 else 'late';identity=(phase,r['payload_sha256'])
    if identity not in versions:counts[phase]+=1;versions.add(identity)
   text=r.get('summary') or r.get('published_argument') or r.get('published_reasons') or 'See reviewed source record.'
   if not isinstance(text,str):text=json.dumps(text,ensure_ascii=False)
   lines += [f"- Available by {available.isoformat()} ({r['kind']}): {text} Source: {r.get('url',r.get('original_url',''))}"]
  if not h['reviewed_evidence_timeline']:lines+=['No curator-reviewed event evidence has yet been admitted.']
  expert_groups={r.get('independence_group',r.get('url')) for r in h['reviewed_evidence_timeline'] if r['kind']=='expert'}
  missing=[p for p in ['early','middle','late'] if not counts[p]];gap=dict(event_key=h['event_key'],verified_onset=h['event_onset_verified'],reviewed_capture_versions_by_phase=dict(counts),missing_phases=missing,coverage_certified=False,first_public_resolution_time_verified=False,independent_label_verified=h['source_verified_label'],expert_independence_groups=len(expert_groups),priority_score=40*int(not h['source_verified_label'])+20*int(not h['event_onset_verified'])+10*len(missing)+10*int(not expert_groups),priority_basis='Heuristic: unverified label 40; unsupported onset 20; missing capture phase 10 each; no expert group 10. Source presence does not certify sufficiency.');gaps.append(gap)
  lines+=['',f"Reviewed capture coverage: early={counts['early']}, middle={counts['middle']}, late={counts['late']}. This measures available versions, not narrative sufficiency.",'', 'Terminal label audit (DO NOT PROMPT): '+('independently source-adjudicated; see isolated adjudication records.' if h['source_verified_label'] else 'provider-reported only; independent adjudication pending.'),'']
 (OUT/'EVENT_HISTORIES_DO_NOT_PROMPT.md').write_text('\n'.join(lines).rstrip()+'\n')
 priority=['# Next evidence reviews — audit only','', 'Priority weights are work-order heuristics, not confidence or probability estimates.','', '| Event | Score | Missing phases | Label verified | Onset anchored |','|---|---:|---|---|---|']
 for g in sorted(gaps,key=lambda g:(-g['priority_score'],g['event_key']))[:30]:priority.append(f"| {g['event_key']} | {g['priority_score']} | {', '.join(g['missing_phases']) or 'None; sufficiency still pending'} | {g['independent_label_verified']} | {g['verified_onset']} |")
 (OUT/'NEXT_REVIEW_QUEUE_DO_NOT_PROMPT.md').write_text('\n'.join(priority)+'\n')
 (OUT/'coverage_gaps_DO_NOT_PROMPT.json').write_text(json.dumps(gaps,indent=2)+'\n')
 status=json.loads((OUT/'STATUS.json').read_text());acq=json.loads((OUT/'archive_acquisition_DO_NOT_PROMPT.json').read_text());counts=collections.Counter(r.get('status','unknown') for r in acq)
 plan=json.loads((OUT/'archive_collection_plan_DO_NOT_PROMPT.json').read_text());queue=json.loads((OUT/'reading_queue_DO_NOT_PROMPT.json').read_text())
 report=f'''# Active lifecycle corpus — 19 November 2026

{status['active_events']} active events ({status['active_btf3_events']} BTF-3), drawn from 160 raw records. Thirteen events are excluded from this edition: eleven unsuitable/disputed questions and two unverified early settlements with still-future fallback windows. No remaining provider-reported resolution date is later than the audit date; a provider label alone is not independent verification. A future market closing date does not invalidate an independently completed underlying event.

There are {status['source_verified_label_core_events']} source-adjudicated label records and {status['lifecycle_checkpoint_candidates']} proposed weekly checkpoints. {status['events_with_verified_onset']} operational episode starts have source anchors. Two events lack a supported pre-resolution starting window and therefore have no checkpoints. Other starts remain proposals requiring review. Exact first public resolution hours and timezone handling still require review.

## Evidence collection and checkpoint rules

Archive acquisition currently records {len(acq)} requests, including {sum(bool(r.get('review_payload_file')) for r in acq)} retrieved payloads. The current collection plan contains {len(plan)} requests; the review queue contains {len(queue)} distinct event/source versions. This is a targeted collection plan, not an exhaustive search of every source. Records include obsolete requests from revised window proposals; these are audit history, not additional evidence. Retrieval never admits a source automatically. {status['new_lifecycle_reviewed_factual_notes']} lifecycle-specific factual paraphrases and {status['new_lifecycle_reviewed_arguments']} attributed arguments carry byte hashes and exact text locators. These supplement the frozen prior editions. Copyrighted article bodies stay in ignored local caches.

Collection targets early, middle and late periods, with weekly checkpoint candidates and a final pre-boundary checkpoint. Mutable pages are represented only by dated archived bytes. Every prompt-visible source capture must precede its checkpoint. Historical events mentioned in a later article do not make that article available earlier. Chronologies and terminal labels remain in DO_NOT_PROMPT artifacts. A single version of a page does not establish continuous coverage.

Expert/public arguments retain their source attribution. Argument weights prioritize expertise and cap dependent-source groups; they are not probabilities. Crowd/market observations are separately labeled proxies, not expert consensus. Missing analyst forecasts remain missing.

See [the latest verification pass](VERIFICATION_PASS_2026-11-19.md) for measured changes, and [the next review queue](NEXT_REVIEW_QUEUE_DO_NOT_PROMPT.md) for priorities.

## Readiness

**Not ready for training.** Zero events have certified full-duration coverage and the approved export is empty. Inspect `coverage_gaps_DO_NOT_PROMPT.json` for per-event early/middle/late gaps and `EVENT_HISTORIES_DO_NOT_PROMPT.md` for partial chronologies. Missing onset evidence, first-resolution timing, independent labels, opinions, and teacher targets remain explicit blockers. Gathering every possible source is not a verifiable completeness standard; each event needs a substantive coverage review.

No model calls were made; inference spending remains $0. Checkpoints before a model's verified training cutoff cannot support a leakage-controlled retrospective test. All checkpoints remain research-only.

## Rebuild

After reviewing new archives, run `python curate_lifecycle_facts.py`, `python curate_lifecycle_onsets.py`, `python curate_lifecycle_labels.py`, `python audit_lifecycle_review_decisions.py`, `python build_lifecycle_dataset.py`, then `python build_lifecycle_report.py`. Outcome acquisition uses `work/btf3-venv/bin/python acquire_lifecycle_outcome_leads.py` and remains isolated from forecasts. Acquisition: `python collect_lifecycle_archives.py --limit 200`. Reading aids: `work/btf3-venv/bin/python extract_lifecycle_reading_aids.py`. Curated additions: `python curate_lifecycle_facts.py`. Run `python -m unittest test_lifecycle_dataset` and the repository suite before use. Older editions are frozen audit inputs, not the active training export.
'''
 (OUT/'README.md').write_text(report);print('Event coverage audits:',len(gaps))
if __name__=='__main__':main()
