"""One dated public crowd forecast per question, labelled by a public dataset.

No analyst reasoning, checkpoint series or teacher generation is required.
Raw labels remain outside the model-input files. Only explicitly resolved binary
labels qualify; a live market price is never a resolution label.
"""
import collections
import datetime as dt
import gzip
import hashlib
import json
import math
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'
OUT=DATA/'simple_forecasting_v1'
AS_OF='2026-11-20T00:00:00+00:00'
MIN_EVENTS=100
SYSTEM='Forecast the event using the supplied dated event description, settlement criteria and crowd probability. Output a probability of Yes. Retain the crowd probability unless the supplied information supports a change.'
POSITIVE=r'(senate|house |president|election|party|prime minister|nominee|tariff|congress|referendum|chancellor|government|mayor|ecb|bank of|central bank|ceasefire|immigra|court|shutdown|minister|governor|fed |nuclear|nato|russia|ukraine|china|iran|policy|legisla|usmca|parliament|strike|ballot|resign|sanction|invasion|military|hamas|hezbollah|houthi|war |war\?|coup|peace|cabinet|ruling|pandemic|measles|vaccine|fda|who |budget|gaza|recognize palestine|reserve bank|rate cut|interest rate)'
NEGATIVE=r'(nba|nfl|mlb|nhl|stanley cup|world cup|fifa|soccer|football|tennis|baseball|hockey|basketball|temperature|snowfall|rainfall|hurricane|tornado|earthquake|grammy|earnings call|oscars|what will.*say|mention.*during|odds (?:dip|hit|reach)|market.*price|lol worlds|esports|satoshi nakamoto|clacton by election|next three decisions|pause–pause|primary and general|\bif\b|\bcombo\b|both win|core four|look positively|\[acx)'


def read(p):return json.loads(p.read_text())
def write(name,obj):(OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def jsonl(name,rs):(OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rs))
def date(s):
    d=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    return d.replace(tzinfo=dt.timezone.utc) if d.tzinfo is None else d

def probability(value):
    if isinstance(value,bool):raise ValueError('Boolean is not a probability')
    p=float(value)
    if not math.isfinite(p) or not 0<=p<=1:raise ValueError('Invalid probability')
    return p

def scope(title):return bool(re.search(POSITIVE,title,re.I)) and not re.search(NEGATIVE,title,re.I)

def criteria(q):
    text=q.get('market_info_resolution_criteria')
    if text and text.strip().lower() not in ('n/a','none'):
        return text,'market_info_resolution_criteria'
    background=q.get('background') or ''
    if re.search(r'\bresolv(?:e|es|ed|ing|ution)\b',background,re.I):
        return background,'background (verbatim published settlement description)'
    return None,None

def label_valid(r):
    return r.get('resolved') is True and type(r.get('resolved_to')) in (int,float) and r['resolved_to'] in (0,1) and date(r['resolution_date'])<date(AS_OF)

def verified(path,expected,compressed=False):
    raw=path.read_bytes()
    if compressed:raw=gzip.decompress(raw)
    if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError(f'Source checksum mismatch: {path.name}')
    return json.loads(raw)

def event_family(q):
    """Conservative shared families keep related targets/platforms in one fold."""
    t=q['question'].lower()
    groups=[
        ('us-iran-israel-2026',['iran','israel','knesset','gaza','hezbollah','hamas','houthi']),
        ('russia-ukraine-2026',['russia','ukraine','putin','zelensky']),
        ('china-taiwan-2026',['china','taiwan']),
        ('uk-politics-2026',['starmer','labour','makerfield','scottish','britain','farage']),
        ('brazil-elections-2026',['brazil','bolsonaro','lula','rio de janeiro','são paulo','sergipe','minas gerais','ceará','pará','bahia','goiás','tocantins','mato grosso','maranhão']),
        ('us-scotus-2026',['supreme court','scotus']),
        ('canada-elections-2026',['canadian','toronto','quebec','québec','hamilton','vancouver','ottawa','alberta']),
        ('nobel-peace-2026',['nobel']),
        ('us-monetary-policy-2026',['fed ','federal reserve','powell']),
        ('german-elections-2026',['german','berlin','sachsen','mecklenburg','osnabrück']),
        ('latvia-elections-2026',['latvia']),('sweden-elections-2026',['swedish']),
        ('serbia-elections-2026',['serbian']),('korea-elections-2026',['seoul','ulsan','gangwon']),
        ('peru-elections-2026',['peruvian','peru ','fujimori']),('public-health-measles-2026',['measles']),
        ('usmca-2026',['usmca']),('us-cabinet-2026',['trump cabinet'])]
    for group,terms in groups:
        if any(x in t for x in terms):return group
    if re.search(r'(house.*(?:seat|race|election|majority|control|midterm)|senate.*(?:seat|race|election|control|midterm)|governor.*(?:race|election)|governorship|gubernatorial|2026.*midterm|democrats.*(?:house|senate)|republicans.*(?:house|senate)|primary|nominee|attorney general.*race|railroad commissioner)',t):return 'us-midterms-2026'
    bank=re.search(r'(bank of [a-z ]+?)(?: (?:hike|cut|raise|maintain|decision)|\?)',t)
    if bank:return 'monetary-policy-2026:'+bank.group(1).strip()
    return 'target:'+hashlib.sha256(normalized_title(t).encode()).hexdigest()[:16]

def normalized_title(title):
    title=re.sub(r'\[yes:.*?\]','',title.lower())
    return ' '.join(re.findall(r'[a-z0-9]+',title))

def split(family):
    # Existing scored cases never become held-out evaluation examples.
    if family in ('us-scotus-2026','us-midterms-2026','uk-politics-2026'):return 'train'
    bucket=int(hashlib.sha256(('simple-crowd-v1:'+family).encode()).hexdigest()[:8],16)%10
    return 'test' if bucket in (0,1) else 'validation' if bucket in (2,3) else 'train'

def make_input(row):
    return dict(event_key=row['event_key'],question=row['question'],event_details=row['event_details'],resolution_criteria=row['resolution_criteria'],forecast_as_of_utc=row['forecast_as_of_utc'],crowd_probability=row['crowd_probability'],crowd_observed_at_utc=row['crowd_observed_at_utc'],crowd_source=row['platform'],crowd_probability_kind=row['crowd_probability_kind'])

def main():
    OUT.mkdir(exist_ok=True)
    original={r['file_provenance']['url']:r for r in read(DATA/'original_rounds.json')}
    proofs=read(DATA/'numeric_baseline_v1/pinned_file_verification_DO_NOT_PROMPT.json')
    observations=collections.defaultdict(list);rejected=[];scope_rows={}
    old_exclusions={r['event_key'] for r in read(DATA/'lifecycle_v3/removed_events_DO_NOT_PROMPT.json')}
    for proof in proofs:
        if proof.get('hash_matches') is not True:raise ValueError('Unverified historical question source')
        doc=verified(ROOT/proof['cache_file'],proof['expected_sha256'],True)
        round_record=original[proof['url']]
        for q in doc['questions']:
            if q['source'] not in ('metaculus','kalshi','polymarket','manifold') or not scope(q['question']):continue
            key=f"{q['source']}:{q['id']}";scope_rows[key]=dict(event_key=key,question=q['question'],platform=q['source'])
            if key in old_exclusions:
                rejected.append(dict(event_key=key,reason='Preserved previous question/timing exclusion'));continue
            rules,origin=criteria(q)
            if not rules:
                rejected.append(dict(event_key=key,reason='No substantive published resolution rules'));continue
            try:
                p=probability(q['freeze_datetime_value']);observed=date(q['freeze_datetime']);available=date(round_record['commit_timestamp'])
                if observed>available or (available-observed).total_seconds()>14*86400:raise ValueError('Invalid or stale historical forecast')
                if q.get('market_info_close_datetime') not in (None,'','N/A') and available>=date(q['market_info_close_datetime']):raise ValueError('Public forecast file not available before market close')
                if available<date('2026-05-01T00:00:00Z') or available>=date(AS_OF):raise ValueError('Outside chosen 2026 forecast window')
            except (ValueError,TypeError,KeyError) as e:
                rejected.append(dict(event_key=key,reason=str(e)));continue
            background=q.get('background')
            if not background or background.strip().lower() in ('n/a','none'):background=None
            observations[key].append(dict(event_key=key,question=q['question'],event_details=background,resolution_criteria=rules,criteria_source_field=origin,platform=q['source'],source_url=q['url'],crowd_probability=p,crowd_probability_kind='community prediction' if q['source']=='metaculus' else 'market-implied probability',crowd_observed_at_utc=observed.isoformat(),forecast_as_of_utc=available.isoformat(),crowd_age_days=round((available-observed).total_seconds()/86400,6),dataset='ForecastBench',dataset_license='CC-BY-SA-4.0',question_source=dict(url=proof['url'],sha256=proof['expected_sha256'],historical_commit_timestamp=round_record['commit_timestamp']),native_platform_history_independently_verified=False))
    # Only now load resolution data; no outcome fields were copied into observations.
    labels=collections.defaultdict(list)
    for proof in read(OUT/'resolution_source_manifest_DO_NOT_PROMPT.json'):
        for r in verified(ROOT/proof['cache_file'],proof['sha256'])['resolutions']:
            if label_valid(r):labels[f"{r['source']}:{r['id']}"].append(dict(record=r,provenance=proof))
    admitted=[]
    for key,versions in observations.items():
        ls=labels.get(key,[])
        if not ls:
            rejected.append(dict(event_key=key,reason='No explicitly resolved binary past outcome'));continue
        if len({l['record']['resolved_to'] for l in ls})!=1:
            rejected.append(dict(event_key=key,reason='Conflicting resolved dataset labels'));continue
        terminal=min(ls,key=lambda l:date(l['record']['resolution_date']))
        # Conservative seven-day gap addresses day-level resolution timestamps.
        bound=date(terminal['record']['resolution_date'])-dt.timedelta(days=7)
        valid=[v for v in versions if date(v['forecast_as_of_utc'])<bound]
        if not valid:
            rejected.append(dict(event_key=key,reason='No published forecast at least seven days before provider resolution date'));continue
        row=min(valid,key=lambda v:v['forecast_as_of_utc'])
        row['family']=event_family(row);row['split']=split(row['family'])
        row['label']=int(terminal['record']['resolved_to']);row['provider_resolution_date']=terminal['record']['resolution_date'];row['label_source']=terminal['provenance'];row['label_verification']='public_dataset_reported; not independently adjudicated'
        admitted.append(row)
    admitted.sort(key=lambda r:((0 if r['platform']=='metaculus' else 1 if r['platform']=='kalshi' else 2 if r['platform']=='polymarket' else 3),r['forecast_as_of_utc'],r['event_key']))
    # Title-exact duplicates are removed, related non-identical targets share folds.
    selected=[];titles={}
    for row in admitted:
        norm=normalized_title(row['question'])
        if norm in titles:
            rejected.append(dict(event_key=row['event_key'],reason='Duplicate question wording',retained_event_key=titles[norm]));continue
        titles[norm]=row['event_key'];selected.append(row)
    review_path=OUT/'SCOPE_REVIEW.json'
    review=read(review_path) if review_path.exists() else {}
    roster=hashlib.sha256(json.dumps([dict(input=make_input(r),family=r['family'],source_sha256=r['question_source']['sha256']) for r in selected],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    reviewed=review.get('roster_sha256')==roster
    inputs=[make_input(r) for r in selected]
    jsonl('event_inputs.jsonl',inputs)
    audits=[dict(event_key=r['event_key'],**{k:v for k,v in r.items() if k not in make_input(r)}) for r in selected]
    jsonl('provenance_and_labels_DO_NOT_PROMPT.jsonl',audits)
    jsonl('scope_inventory_REVIEW_ONLY.jsonl',list(scope_rows.values()))
    jsonl('rejections_DO_NOT_PROMPT.jsonl',rejected)
    exclusion_file=OUT/'verification/excluded_events_DO_NOT_PROMPT.json'
    excluded={r['event_key'] for r in read(exclusion_file)} if exclusion_file.exists() else set()
    eligible=[r for r in selected if r['event_key'] not in excluded]
    for fold in ('train','validation','test'):
        rs=[r for r in eligible if r['split']==fold] if reviewed and len(eligible)>=MIN_EVENTS else []
        jsonl(f'{fold}.jsonl',[dict(event_key=r['event_key'],family=r['family'],input=make_input(r),label=r['label'],crowd_probability=r['crowd_probability']) for r in rs])
    (OUT/'approved_training_export.jsonl').write_bytes((OUT/'train.jsonl').read_bytes())
    summary=dict(scope_review_passed=reviewed,roster_sha256=roster,status='SIMPLIFIED_SUPERVISED_TRAINING_DATA_READY',as_of_utc=AS_OF,scope='politics and current events; AI-curator title/scope review after domain screening; no sports or weather',selection='public historical platform probability first, dataset metadata/outcome joined on source+ID; earliest eligible public observation, never selected by Brier score',events=len(selected),event_families=len({r['family'] for r in selected}),platform_events=dict(collections.Counter(r['platform'] for r in selected)),split_events=dict(collections.Counter(r['split'] for r in eligible)),split_families={s:len({r['family'] for r in eligible if r['split']==s}) for s in ('train','validation','test')},missing_background_events=sum(r['event_details'] is None for r in selected),one_record_per_question=True,checkpoints_required=False,expert_analysis_required=False,teacher_reasoning_required=False,minimum_starter_events=MIN_EVENTS,minimum_size_met=len(selected)>=MIN_EVENTS,training_data_ready=len(selected)>=MIN_EVENTS and reviewed,training_started=False,training_launch_remaining=['Choose exact Llama base checkpoint and implement proper probability loss.'],evaluation_limits='Conservative family splits reduce overlap; question counts are not independent-event counts and the sample is not representative of all politics.',label_basis='Explicitly resolved binary public dataset records, accepted as provider ground truth by simplified protocol. No independent outcome verification claimed.',model_calls=0,inference_spend_usd=0)
    if not reviewed:summary['status']='SIMPLIFIED_SCOPE_REVIEW_PENDING'
    individual_policy=OUT/'verification/POLICY.json'
    verify_individually=individual_policy.exists() and read(individual_policy).get('active')
    summary['provider_labelled_data_prepared']=len(selected)>=MIN_EVENTS and reviewed
    if verify_individually:
        summary['status']='PROVIDER_LABELLED_CANDIDATES_REQUIRING_EVENT_VERIFICATION'
        summary['training_data_ready']=False
        summary['verified_subset_status']='verification/STATUS.json'
    write('STATUS.json',summary)
    write('training_recipe.json',dict(task='probabilistic outcome forecasting conditional on crowd baseline',base_model='Llama (exact checkpoint to be chosen)',adapter='LoRA',objective='binary cross entropy or Brier loss against label; output p_yes',recommended_parameterization='sigmoid(logit(clipped crowd_probability) + learned residual)',not_sft_targets='Do not train the model to emit outcome 0/1 as if it were a well-calibrated probability or fabricate an ideal adjustment.',optimization_file='train.jsonl',tuning_file='validation.jsonl',final_evaluation_file='test.jsonl',metrics=['Brier','log loss','improvement over crowd alone','learned blend tuned only on validation'],analyst_reasoning_required=False,checkpoint_series_required=False,training_started=False))
    lines=['# Simplified crowd-first forecasting dataset','',f"{len(selected)} forecasting questions in {summary['event_families']} conservative families; one dated crowd forecast each. Export splits after exclusions: {summary['split_events']}. The frozen source inventory retains excluded rows for audit.",'', 'The public ForecastBench dataset supplies event wording, descriptions, settlement criteria and explicitly resolved binary labels. Its platform source+ID joins forecasts directly to outcomes. Metaculus then Kalshi receive priority; Polymarket and Manifold add coverage. This broader source policy follows the user request to use public datasets and start with events that already have crowd probabilities. BTF-3 is retained as a supplemental source, not a mandatory cross-dataset join.','', 'No analyst opinions, written reasoning, manual narrative coverage, independent label adjudication or multiple checkpoints are required by this edition. Previous exclusions are preserved. Labels are accepted as public-dataset ground truth, with that limitation recorded. Forecasts are ForecastBench-reported historical platform forecasts; native history is not generally independently verified.','', 'Inputs come from checksum-verified historical public commits. One earliest eligible observation is retained per question; its public-file availability follows the underlying observation and must precede the provider resolution date by at least seven days. This date gap is a conservative screen, not proof of the exact first public resolution time. Missing background is null, not invented; those inputs provide the question and substantive rules only. Some platform descriptions primarily restate settlement rules, rather than supply fresh news.','', 'Train only on `train.jsonl`; use `validation.jsonl` for tuning and `test.jsonl` once for final evaluation. `event_inputs.jsonl` contains no outcomes. `provenance_and_labels_DO_NOT_PROMPT.jsonl` retains source hashes and labels. Correlated questions share families; source IDs do not imply statistical independence. AI-curator scope review and conservative shared-family assignments are recorded. Different outcomes of the same wider event may remain as separate questions in the same split. Family grouping is deliberately broad; held-out scores are a pilot, not a representative benchmark.','', 'The LoRA task is outcome-supervised probabilistic prediction conditioned on crowd probability, not rationale imitation. See `training_recipe.json`. Binary outcomes are targets for a proper probability loss, not instructions to give certain 0/1 forecasts. No model calls or training have run.','', '## Sources and licensing','', 'ForecastBench: https://github.com/forecastingresearch/forecastbench-datasets — dataset **CC BY-SA 4.0**, confirmed from its pinned README and LICENSE (the attached conversation’s claim of unrestricted use was incorrect). Attribute Forecasting Research Institute and the ForecastBench authors; retain the dataset attribution/share-alike notice when sharing derived data. BTF-3 (separate legacy research branch) is CC BY-NC 4.0 and is not silently mixed into this export.','', 'Rebuild with `python acquire_simple_forecastbench.py` to cache pinned current resolution files, then `python build_simple_forecasting_dataset.py`. Historical question caches are the existing verified numeric-baseline sources. Active registry points only here; legacy checkpoint exports remain audit material.','', '| Platform | Event questions |','|---|---|']
    lines += [f'| {k} | {v} |' for k,v in summary['platform_events'].items()]
    lines+=['','## Event index','','| Split | Source ID | Question |','|---|---|---|']+[f"| {r['split']} | {r['event_key']} | {r['question'].replace('|','/')} |" for r in selected]
    if verify_individually:
        lines[2:2]=['**Candidate inventory only.** The current user request requires individual background and outcome verification. Use [the verified subset](verification/README.md) for current approved records; provider-labelled exports here are historical preparation artifacts, not the active training release.','']
    (OUT/'README.md').write_text('\n'.join(lines)+'\n')
    registry=read(DATA/'ACTIVE_CORPUS.json');registry['status']=summary['status'];registry['active_protocol']='SIMPLE_FORECASTING_POLICY.json';prefix='simple_forecasting_v1/'
    registry['active_dataset']=dict(directory='simple_forecasting_v1',active_questions=prefix+'event_inputs.jsonl',input_candidate_file=prefix+'event_inputs.jsonl',approved_export=prefix+'approved_training_export.jsonl',status_file=prefix+'STATUS.json',readiness_report=prefix+'README.md',active_events=len(selected),event_families=summary['event_families'],checkpoint_candidates=0,approved_training_records=summary['split_events'].get('train',0),validation_file=prefix+'validation.jsonl',test_file=prefix+'test.jsonl')
    registry['previous_branches_are_frozen_audit_inputs_not_active_training_exports']=True
    (DATA/'ACTIVE_CORPUS.json').write_text(json.dumps(registry,indent=2)+'\n')
    if verify_individually:
        from verify_simple_forecasting_events import build as build_verified
        build_verified()
    print(json.dumps(summary,indent=2));return summary

if __name__=='__main__':main()
