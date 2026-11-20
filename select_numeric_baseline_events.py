"""Select documented public numerical baselines; never infer missing human odds."""
import gzip
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'training_data'
OUT = DATA / 'numeric_baseline_v1'
POLICY = DATA / 'NUMERIC_BASELINE_POLICY.json'


def read(path):
    return json.loads(path.read_text())


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def stamp(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def normalized(value):
    return ' '.join((value or '').split())


def validate_observation(question, event, control, published_at):
    """Fail closed on absent odds, missing rules, mismatches or late availability."""
    if isinstance(question.get('freeze_datetime_value'), bool):
        return 'invalid_probability'
    try:
        probability = float(question['freeze_datetime_value'])
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            return 'invalid_probability'
        observed = stamp(question['freeze_datetime'])
        published = stamp(published_at)
        stop = stamp(control['forecast_exclusion_at_or_after_utc'])
    except (ValueError, TypeError, KeyError, AttributeError):
        return 'missing_probability_or_dated_availability'
    criteria = normalized(question.get('market_info_resolution_criteria'))
    if criteria.lower() in ('', 'n/a', 'none', 'unknown'):
        return 'missing_public_resolution_rules'
    if criteria != normalized(event.get('resolution_criteria')):
        return 'resolution_criteria_mismatch'
    if normalized(question.get('question')) != normalized(event.get('question')):
        return 'question_text_mismatch'
    if observed > published:
        return 'observation_after_publication'
    if observed >= stop or published >= stop:
        return 'not_available_before_forecast_stop'
    return None


def main():
    simplified=DATA/'SIMPLE_FORECASTING_POLICY.json'
    if simplified.exists() and read(simplified).get('active'):
        from build_simple_forecasting_dataset import main as build_simple
        return build_simple()
    OUT.mkdir(exist_ok=True)
    events = {q['event_key']: q for q in rows(DATA / 'lifecycle_v3/active_questions_REVIEW_ONLY.jsonl')}
    controls = {r['event_key']: r for r in read(DATA / 'lifecycle_v3/event_window_controls_DO_NOT_PROMPT.json')}
    proofs = {r['url']: r for r in read(OUT / 'pinned_file_verification_DO_NOT_PROMPT.json')}
    accepted, rejected, seen, cache = [], [], set(), {}
    for filename in ['original_rounds.json', 'expansion/pinned_rounds.json']:
        for round_record in read(DATA / filename):
            provenance = round_record.get('file_provenance', round_record.get('provenance', {}))
            proof = proofs.get(provenance.get('url'), {})
            if provenance.get('url') not in cache:
                candidates = {}
                if proof.get('hash_matches') and proof.get('status') == 'verified_pinned_public_file':
                    raw = gzip.decompress((ROOT / proof['cache_file']).read_bytes())
                    if hashlib.sha256(raw).hexdigest() == provenance.get('sha256') == proof.get('actual_sha256'):
                        doc = json.loads(raw)
                        candidates = {(q['source'], str(q['id'])): q for q in doc['questions']}
                cache[provenance.get('url')] = candidates
            original = cache[provenance.get('url')]
            for q in round_record['questions']:
                key = f"{q['source']}:{q['id']}"
                identity = (key, round_record['round'])
                if key not in events or identity in seen:
                    continue
                seen.add(identity)
                authoritative = original.get((q['source'], str(q['id'])))
                fields = ['question', 'market_info_resolution_criteria', 'freeze_datetime', 'freeze_datetime_value', 'url']
                error = 'unverified_or_modified_public_file' if authoritative is None or any(q.get(f) != authoritative.get(f) for f in fields) else validate_observation(q, events[key], controls[key], round_record['commit_timestamp'])
                if error:
                    rejected.append(dict(event_key=key, round=round_record['round'], reason=error))
                    continue
                accepted.append(dict(event_key=key, platform=q['source'], probability=float(q['freeze_datetime_value']), probability_kind='ForecastBench-reported frozen community prediction' if q['source']=='metaculus' else 'ForecastBench-reported frozen market price', observed_at_utc=q['freeze_datetime'], public_availability_bound_utc=round_record['commit_timestamp'], earliest_permitted_checkpoint_utc=round_record['commit_timestamp'], source_url=q['url'], frozen_public_file_url=provenance['url'], public_file_sha256=provenance['sha256'], native_history_independently_verified=False, forecast_stop_exclusive_utc=controls[key]['forecast_exclusion_at_or_after_utc'], limitations=['Historical platform forecast transcribed by ForecastBench; native platform history not independently verified.', 'Use only at or after public_availability_bound_utc, retain observation age; never treat settlement as a forecast.']))
    eligible = {r['event_key'] for r in accepted}
    histories = {r['event_key']:r for r in rows(DATA/'lifecycle_v3/event_histories_DO_NOT_PROMPT.jsonl')}
    questions = []
    for key in eligible:
        q = dict(events[key])
        platform = key.split(':', 1)[0]
        q.update(numeric_baseline_eligible=True, source_verified_label=bool(histories.get(key,{}).get('source_verified_label')), priority_tier=1 if platform in ('metaculus','kalshi') else 2, training_ready=False, model_test_allowed=False, admission_basis='documented_exact_target_public_numerical_forecast', remaining_gates=['Review dated evidence and analyst reasoning for each checkpoint.', 'Verify outcome label, timing and family split.', 'Generate correction-only targets from the published baseline and audit citations.'])
        questions.append(q)
    questions.sort(key=lambda q:(q['priority_tier'],not q['source_verified_label'],q['event_key']))
    exclusions=[dict(event_key=k,question=q['question'],reason='No qualifying exact-target pre-resolution public numerical probability documented in collected evidence.', status='rejected_from_active_dataset', reentry_requires='Verified public crowd or expert numerical probability, exact target and pre-cutoff availability. Qualitative agreement, curator odds and model estimates do not qualify.') for k,q in events.items() if k not in eligible]
    for name, records in [('questions_REVIEW_ONLY.jsonl',questions),('numerical_baselines_REVIEW_ONLY.jsonl',accepted),('excluded_events_DO_NOT_PROMPT.jsonl',exclusions),('rejected_observations_DO_NOT_PROMPT.jsonl',rejected)]:
        (OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
    (OUT/'approved_training_export.jsonl').write_text('')
    counts={p:sum(q['event_key'].startswith(p+':') for q in questions) for p in ['metaculus','kalshi','polymarket']}
    status=dict(status='NUMERIC_BASELINE_ELIGIBLE_RESEARCH_ONLY',research_events_audited=len(events),eligible_events=len(questions),excluded_events=len(exclusions),numerical_observations=len(accepted),platform_events=counts,approved_training_records=0,model_calls=0,prior_two_event_pilot='Superseded: its AI-synthesized baselines do not satisfy the public numerical probability requirement.', selection_bias='Probability availability selects a subset; report this coverage filter in future evaluation. Previous exclusions remain excluded.')
    (OUT/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    lines=['# Public numerical baseline selection','',f"{len(questions)} eligible research events; {len(exclusions)} rejected from the 139-event research inventory. {len(accepted)} dated numerical observations. No training records approved under this protocol.",'','Metaculus and Kalshi are priority tier 1; other documented crowd markets are tier 2. Verified outcome labels break ties, but do not waive evidence requirements. Expert numerical forecasts can qualify after exact-target/source/date review; none are automatically admitted from qualitative commentary.','', 'All admitted observations were checked against SHA-256-verified, commit-pinned public ForecastBench files. They are ForecastBench-reported platform probabilities, not AI consensus. Native platform history generally remains unverified. Observation time and public-file availability time are separate: a checkpoint must be at or after the latter and before the event forecast stop. Background and source bodies are not automatically approved as model inputs.','', 'The previous two-event pilot remains in lifecycle_v3/focus_batch for audit only. Its synthetic baselines are disallowed here. Earlier unsuitable/future/timing exclusions remain in force. The rejection list means no qualifying odds are documented in our evidence, not that none exist anywhere.','', 'Rebuild: `python select_numeric_baseline_events.py` (requires ignored cached pinned files). Release and corpus rebuilds reapply this selection. Qwen must only adjust a supplied public baseline; do not ask it to invent consensus.','', '| Priority | Event | Question | Verified label |','|---|---|---|---|']
    lines += [f"| {q['priority_tier']} | {q['event_key']} | {q['question'].replace('|','/')} | {q['source_verified_label']} |" for q in questions]
    (OUT/'README.md').write_text('\n'.join(lines)+'\n')
    registry=read(DATA/'ACTIVE_CORPUS.json')
    registry['status']=status['status']
    registry['numeric_baseline_policy']='NUMERIC_BASELINE_POLICY.json'
    prefix='numeric_baseline_v1/'
    registry['active_dataset']=dict(directory='numeric_baseline_v1',active_questions=prefix+'questions_REVIEW_ONLY.jsonl',input_candidate_file=prefix+'numerical_baselines_REVIEW_ONLY.jsonl',approved_export=prefix+'approved_training_export.jsonl',status_file=prefix+'STATUS.json',readiness_report=prefix+'README.md',active_events=len(questions),checkpoint_candidates=0,numerical_baseline_observations=len(accepted),approved_training_records=0)
    registry['research_inventory']['shelved_events']=len(exclusions)
    registry['qwen_experiment_inference_spend_usd']=0.02137205
    registry['qwen_experiment_total_charged_or_reserved_usd']=0.03875398
    registry['qwen_spending_ledger']='../runs/focused-qwen-2026-11-20/spending_ledger.json'
    (DATA/'ACTIVE_CORPUS.json').write_text(json.dumps(registry,indent=2)+'\n')
    print(json.dumps(status))
    return status

if __name__ == '__main__':
    main()
