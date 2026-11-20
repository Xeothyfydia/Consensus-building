"""Active historical corpus with event exclusions, lifecycle plans and cutoff-safe packets.
Raw prior editions stay immutable for audit. Actual endpoints live only in DO_NOT_PROMPT.
No model calls, labels in prompts, or automatic narrative sufficiency claims.
"""
import collections,datetime as dt,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'training_data';OUT=DATA/'lifecycle_v3'
AS_OF=dt.datetime(2026,11,19,tzinfo=dt.timezone(dt.timedelta(hours=8))).astimezone(dt.timezone.utc)
def read(path,default=None):
 p=DATA/path;return json.loads(p.read_text()) if p.exists() else default
def rows(path):return [json.loads(s) for s in (DATA/path).read_text().splitlines() if s.strip()]
def write(name,data): (OUT/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def jsonl(name,data):(OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in data))
def time(s):
 t=dt.datetime.fromisoformat(str(s).replace('Z','+00:00'));return t.replace(tzinfo=dt.timezone.utc) if t.tzinfo is None else t.astimezone(dt.timezone.utc)
def capture(r):return dt.datetime.strptime(r['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
def applicable_sources(sources,cutoff,rules,field='superseded_source_ids'):
 """Keep superseded material in history; only expose it before the dated update."""
 hidden={sid for rule in rules if capture(rule)<cutoff for sid in rule.get(field,[])}
 return [r for r in sources if r['source_id'] not in hidden]
def bind_document_groups(sources):
 """Merge document aliases without splitting previously established dependencies."""
 parent={}
 def find(x):
  parent.setdefault(x,x)
  if parent[x]!=x:parent[x]=find(parent[x])
  return parent[x]
 for r in sources:
  url=r.get('url','unknown-source').rstrip('/');group=r.get('independence_group',url)
  a,b=find('url:'+url),find('group:'+group)
  if a!=b:parent[max(a,b)]=min(a,b)
 for r in sources:r['independence_group']=find('url:'+r.get('url','unknown-source').rstrip('/'))
# Conservative removal from the active edition, without silently rewriting targets.
EXCLUDE={
'btf3:c8fd01f6':'City of Marktredwitz named with farmer docket 9 A 1.26; city docket is 9 A 2.26.',
'btf3:da65272f':'Title requires an injunction before June 30 effectiveness, while criteria admit orders through July 1; incompatible forecast deadlines.',
'btf3:f3d67bd2':'Pung criteria misdescribe surplus retention; legal target requires correction and a new question version.',
'btf3:85aa7738':'Treaty extension versus qualifying signed strategic document cannot be matched reliably to these criteria.',
'btf3:9aa90ddb':'Question conflates North East State of Somalia and Puntland/electoral authorities.',
'btf3:9df9e8a6':'Bahamian election-petition provider label conflicts with filing report; designated confirmation absent.',
'metaculus:43283':'RoboTracker measurement threshold lacks an independently established crossing timestamp.',
'metaculus:40701':'AI-generated-song classification and first qualifying chart-entry date cannot be matched reliably.',
'metaculus:44913':'Ottawa provider resolution precedes official election day; label/date pairing remains disputed.',
'kalshi:CONTROLS-2026-D':'Future February 2027 fallback; early media-call settlement branch has not been independently adjudicated.',
'kalshi:KXFLPROPERTYTAX-26NOV03':'Pinned amendment title and live legislative identifier conflict; exact target remains unverified.',
'kalshi:KXBULGARIAPRES-26NOV15-IYOT':'Provider settlement precedes the reported election; target/date pairing remains disputed.',
'metaculus:44553':'2026 annual window remains open; claimed early positive inflation resolution lacks independent support.'}
# No defensible pre-resolution window at the supplied BTF-3 reference date.
TIMING_EXCLUDE=['b941b355','cce974e6','d22bd1f1','d8d1e6cc','df373a42','e7bc952c','f7aa0547','98ece8d0']
EXCLUDE.update({'btf3:'+key:'Supplied benchmark reference is at or after the source-supported conservative resolution bound. Earlier hypothetical forecasts are not substitutes for a verifiable original forecasting window; timezone/timing clarification is required for reinstatement.' for key in TIMING_EXCLUDE})
# These are *possible first-decisive-day* safety bounds, not certified first-public hours.
# An endpoint-day midnight excludes the whole day from forecasts, conservatively.
EARLY={
'8a03f5c1':'2026-06-24','b941b355':'2026-05-24','c8c21aa2':'2026-06-11','c8f11f21':'2026-06-03',
'e7bc952c':'2026-05-14','ecc8dec8':'2026-06-15','f7aa0547':'2026-05-17',
'188b4bac':'2026-05-25','98ece8d0':'2026-05-14','0b7e0ac1':'2026-06-11',
'4e8b4e0d':'2026-06-06','82f810af':'2026-05-30','8d2bc0c7':'2026-06-29',
'94ab0498':'2026-06-10','d8d1e6cc':'2026-05-28','3d8d6853':'2026-06-20',
'8e8f1bb9':'2026-06-01','9ecfdd5e':'2026-06-05'}

def btf_deadline_end(e):
 # These are criteria deadlines, not the provider's expected-resolution estimate.
 days={'bc22ea66':'2026-06-30','c9fc5d2e':'2026-06-30','d364fde8':'2026-06-30','875db6ec':'2026-06-30','92c5747b':'2026-06-30','9e6a11d8':'2026-06-30','ab3eb23a':'2026-06-30','09292f3e':'2026-06-15','0b7e0ac1':'2026-07-01','188b4bac':'2026-07-01','3d8d6853':'2026-06-20','4e8b4e0d':'2026-07-01','70f4a97c':'2026-06-21','7acc4886':'2026-06-15','8a81bd50':'2026-06-30','8e8f1bb9':'2026-06-01','9ecfdd5e':'2026-06-30'}
 prefix=e['event_key'][5:13];day=days.get(prefix,'2026-07-01');text=e['criteria'];offsets=set()
 for sign,hours,minutes in re.findall(r'UTC\s*([+-])\s*(\d{1,2})(?::(\d{2}))?',text):offsets.add((1 if sign=='+' else -1)*(int(hours)*60+int(minutes or 0)))
 minutes=next(iter(offsets)) if len(offsets)==1 else 0
 if not offsets:
  for pattern,value in [(r'\bCEST\b',120),(r'\bBST\b|London time',60),(r'\bEDT\b|Eastern Time|\bET\b',-240),(r'Central Time',-300),(r'\bPET\b',-300),(r'\bBRT\b|Bras.lia',-180),(r'\bKST\b',540),(r'\bTRT\b|\bEAT\b',180)]:
   if re.search(pattern,text,re.I):minutes=value;break
  else:
   if e['raw']['region']=='India' and re.search(r'\bIST\b',text):minutes=330
 return time(day)+dt.timedelta(days=1,minutes=-minutes)

def build():
 OUT.mkdir(exist_ok=True)
 from curate_lifecycle_facts import validate
 for note in read('lifecycle_v3/reviewed_fact_specs.json',[])+read('lifecycle_v3/reviewed_opinion_specs.json',[]):validate(note)
 btf=rows('btf3/selected_event_packets_REVIEW_ONLY.jsonl');co=rows('cohort.jsonl');exp=rows('expansion/independent_event_candidates.jsonl');direct=read('expansion/direct_platform_candidates_DO_NOT_PROMPT.json')['candidates'];legacy_packets=rows('v2/screened_checkpoints.jsonl');legacy_raw=rows('checkpoints.jsonl');old_defs={r['event_key']:r for r in legacy_raw};stubs=rows('expansion/checkpoint_research_stubs.jsonl');stub_by=collections.defaultdict(list)
 for r in stubs:stub_by[r['event_key']].append(r)
 provider={r['event_key']:r for r in rows('outcome_labels_DO_NOT_PROMPT.jsonl')}
 audits=[]
 for name in ['court_label_adjudications_DO_NOT_PROMPT.json','other_label_adjudications_DO_NOT_PROMPT.json','extended_label_adjudications_DO_NOT_PROMPT.json','round2_label_adjudications_DO_NOT_PROMPT.json']:audits+=read('btf3/'+name,[])
 from curate_lifecycle_labels import validate_label
 for r in read('lifecycle_v3/label_adjudications_DO_NOT_PROMPT.json',[]):validate_label(r);audits.append(r)
 for r in read('lifecycle_v3/focused_label_adjudications_DO_NOT_PROMPT.json',[]):validate_label(r);audits.append(r)
 verified={r['event_key']:r for r in audits};court_days={r['event_key']:r['decision_date'] for r in read('btf3/court_label_adjudications_DO_NOT_PROMPT.json',[])}
 old_bounds={r['event_key']:r['generation_before_utc'] for r in read('v2/timing_registry.json',[])}
 old_bounds.update({r['event_key']:r['conservative_exclusion_from_utc'] for r in read('expansion/timing_screen_AUDIT_ONLY.json',[])})
 sources=collections.defaultdict(list)
 for r in rows('btf3/reviewed_factual_notes.jsonl')+rows('btf3/reviewed_opinions.jsonl')+read('lifecycle_v3/reviewed_fact_specs.json',[])+read('lifecycle_v3/reviewed_opinion_specs.json',[]):
  sources[r['event_key']].append(dict(r,kind='fact' if 'summary' in r else r['kind']))
 for r in rows('expansion/reviewed_evidence.jsonl'):
  sources[r['event_key']].append(dict(r,url=r['original_url'],kind='fact' if r['source_class'] in ['fact','factual','factual_context'] else 'expert' if r['source_class']=='analyst' else 'public'))
 for p in legacy_packets:
  for field,kind in [('factual_sources','fact'),('analyst_sources','expert'),('public_sources','public')]:
   for r in p.get(field,[]):sources[p['event_key']].append(dict(r,kind=kind,event_key=p['event_key']))
 # Restore attribution stripped by older packet schemas, using exact archived identity.
 reviewed_identity={(r['source_id'],r['payload_sha256'],r['capture_timestamp'],r['url']):r for r in rows('reviewed_sources.jsonl')}
 classifications=[]
 for key,ss in sources.items():
  for source in ss:
   original=reviewed_identity.get((source['source_id'],source['payload_sha256'],source['capture_timestamp'],source['url']),{})
   for field in ['author','publication_date','reported_probability','reported_event','exact_event_match_verified','commentator_tier','expertise_evidence','limitations','counterarguments','independence_group']:
    if original.get(field) is not None:source.setdefault(field,original[field])
   if source.get('reported_probability') is not None:
    source['probability_owner']=source.get('author') or 'Source-attributed analyst; identity review pending';source['reported_probability_is_consensus']=False
   if 'whitehouse.senate.gov' in source['url'] and source['kind']=='expert':
    classifications.append(dict(event_key=key,source_id=source['source_id'],old_kind='expert',new_kind='public',reason='Senator’s advocacy press release is an interested stakeholder view.',forecast_input_forbidden=True));source.update(kind='public',author='Senator Sheldon Whitehouse / Senate office',uncapped_weight=1.0)
   if 'mi5.gov.uk/threats-and-advice/terrorism-threat-levels' in source['url'] and source['kind']=='expert':
    classifications.append(dict(event_key=key,source_id=source['source_id'],old_kind='expert',new_kind='fact',reason='Official current threat-level reporting is a state-of-the-world fact, not an independent probability forecast.',forecast_input_forbidden=True));source['kind']='fact'
 write('source_classification_corrections_DO_NOT_PROMPT.json',classifications)
 excluded_versions={(r['event_key'],r['payload_sha256']) for r in read('lifecycle_v3/source_review_decisions_DO_NOT_PROMPT.json',[])}
 for key,ss in sources.items():
  sources[key]=list({(r['payload_sha256'],r['kind'],r.get('author')):r for r in ss if r.get('capture_timestamp') and r.get('payload_sha256') and (key,r['payload_sha256']) not in excluded_versions}.values())
  bind_document_groups(sources[key])
 inventory=[]
 for e in btf:inventory.append(dict(event_key=e['event_key'],question=e['question'],criteria=e['resolution_criteria'],branch='btf3',first_question_reference=e['information_cutoff_utc'],provider_end=e['expected_resolution_date'],family=e['correlation_cluster'],raw=e))
 for e in co:
  d=old_defs[e['event_key']];refs=[p['information_cutoff_utc'] for p in legacy_raw if p['event_key']==e['event_key']];inventory.append(dict(event_key=e['event_key'],question=e['question'],criteria=d['resolution_criteria'],branch='legacy',first_question_reference=min(refs),provider_end=provider[e['event_key']]['resolution_date'],family=e['event_family'],raw=e))
 for e in exp:
  refs=[p['information_cutoff_utc'] for p in stub_by[e['event_key']]];inventory.append(dict(event_key=e['event_key'],question=e['question'],criteria=e['rules'],branch='expansion',first_question_reference=min(refs),provider_end=provider[e['event_key']]['resolution_date'],family=e['proposed_family'],raw=e))
 for e in direct:inventory.append(dict(event_key=e['event_key'],question=e['question'],criteria=e['rules_primary']+'\n'+e['rules_secondary'],branch='direct',first_question_reference=e['open_time'],provider_end=e['close_time_NOT_first_public_signal'],family=e['family'],raw=e))
 if len({e['event_key'] for e in inventory})!=len(inventory):raise ValueError('Duplicate IDs in combined corpus')
 proxies=collections.defaultdict(list)
 for r in read('btf3/verified_crowd_proxies.json',[]):
  proxies[r['event_key']].append(dict(source_url=r['source_url'],archive_url=r['archive_url'],payload_sha256=r['payload_sha256'],probability=r['probability'],observed_at_utc=r['observed_no_later_than_utc'],available_no_later_than_utc=r['observed_no_later_than_utc'],exact_target_match=False,expert_consensus=False,human_only_participation_verified=False,limits=r['limits']))
 for p in legacy_packets:
  proxy=p.get('human_consensus',{}).get('crowd_proxy')
  if proxy:
   proxies[p['event_key']].append(dict(probability=proxy['probability'],observed_at_utc=proxy['observed_at_utc'],available_no_later_than_utc=max(time(proxy['observed_at_utc']),time(p['information_cutoff_utc'])).isoformat(),source_url=proxy.get('source_url'),type='benchmark_reported_crowd_or_market_proxy',exact_target_match=None,expert_consensus=False,human_only_participation_verified=False,availability_basis='Conservatively withheld until original reviewed snapshot; earlier claimed observation alone is not proof of earlier public availability.'))
 for p in stubs:
  proxies[p['event_key']].append(dict(value_as_recorded=p['dated_market_value'],observed_at_utc=p['market_value_observed_at'],available_no_later_than_utc=max(time(p['market_value_observed_at']),time(p['information_cutoff_utc'])).isoformat(),type='benchmark_reported_crowd_or_market_proxy',exact_target_match=None,expert_consensus=False,human_only_participation_verified=False,availability_basis='Conservative original pinned-snapshot checkpoint; exact market/human participation audit pending.'))
 for key,pr in proxies.items():proxies[key]=list({json.dumps(r,sort_keys=True):r for r in pr}.values())
 from build_lifecycle_episode_anchors import validate_anchor
 anchors={r['event_key']:r for r in read('lifecycle_v3/forecast_episode_anchors_DO_NOT_PROMPT.json',[])}
 for r in anchors.values():validate_anchor(r)
 onsets={r['event_key']:r for r in read('lifecycle_v3/onset_reviews_DO_NOT_PROMPT.json',[])}
 scope_controls=read('lifecycle_v3/opinion_scope_controls_DO_NOT_PROMPT.json',[])
 active=[];excluded=[];controls=[];plans=[];histories=[];packets=[];core=[]
 for e in inventory:
  key=e['event_key'];end=time(e['provider_end']);reason=next((reason for prefix,reason in EXCLUDE.items() if key.startswith(prefix)),None)
  # Actual event resolution is distinct from a market's possibly later close.
  future=end>AS_OF
  if reason or future:
   excluded.append(dict(event_key=key,question=e['question'],branch=e['branch'],reason=reason or 'Reported resolution is in the future as of the Singapore-date audit.',removal_category='forecast_date_not_verifiably_before_resolution' if any(key.startswith('btf3:'+p) for p in TIMING_EXCLUDE) else 'unverified_early_resolution_with_future_contingency' if key in ['metaculus:44553','kalshi:CONTROLS-2026-D'] else 'future_resolution' if future else 'unsuitable_or_disputed_question_event',raw_record_retained_for_audit=True,forecast_input_forbidden=True));continue
  first=time(e['first_question_reference']);ss=sources[key];dates=[]
  rules=[r for r in scope_controls if r['event_key']==key]
  for rule in rules:
   if not any(s['payload_sha256']==rule['update_payload_sha256'] and s['capture_timestamp']==rule['capture_timestamp'] for s in ss):raise ValueError('Opinion supersession update not bound to reviewed evidence')
  for r in ss:
   day=r.get('publication_date_claim') or r.get('publication_date')
   if day:
    try:
     d=time(day)
     # Earlier treaties/statutes remain precursor context, not an asserted onset.
     if d.year>=2025 and d<first:dates.append(d)
    except ValueError:pass
  start=min([first]+dates+([time(e['raw']['dataset_date_cutoff_start'])] if e['branch']=='btf3' else []))
  if key in onsets:start=time(onsets[key]['episode_start_date'])
  background_start=start
  start=time(anchors[key]['forecast_start_utc']) if key in anchors else first
  background_start=min(background_start,start)
  # BTF-3 has naive expected dates, not verified end-of-day timestamps.
  scope_end=btf_deadline_end(e) if e['branch']=='btf3' else end
  if key in verified and verified[key].get('actual_resolution_date'):scope_end=time(verified[key]['actual_resolution_date'])+dt.timedelta(days=1)
  if key in verified and verified[key].get('outcome_verified_by_date'):scope_end=time(verified[key]['outcome_verified_by_date'])+dt.timedelta(days=1)
  boundary=scope_end;basis='provider_deadline_or_resolution_day_requires_temporal_review'
  if key in verified and verified[key].get('actual_resolution_date'):boundary=min(boundary,time(verified[key]['actual_resolution_date']));basis='source_adjudicated_decision_day_conservative_midnight'
  if key in verified and verified[key].get('conservative_forecast_exclusion_utc'):boundary=min(boundary,time(verified[key]['conservative_forecast_exclusion_utc']));basis='source_adjudicated_conservative_bound'
  if key in old_bounds and not (verified.get(key,{}).get('supersedes_provider_resolution_date') or verified.get(key,{}).get('supersedes_conservative_timing_bound')):boundary=min(boundary,time(old_bounds[key]));basis='existing_conservative_timing_review'
  if key in court_days:boundary=min(boundary,time(court_days[key]));basis='official_court_decision_day_conservative_midnight'
  for prefix,day in EARLY.items():
   if key.startswith('btf3:'+prefix):boundary=min(boundary,time(day));basis='documented_possible_decisive_day_conservative_midnight'
  if e['branch']=='btf3' and basis in ['official_court_decision_day_conservative_midnight','documented_possible_decisive_day_conservative_midnight']:scope_end=boundary+dt.timedelta(days=1)
  public=dict(event_key=key,question=e['question'],resolution_criteria=e['criteria'],branch=e['branch'],correlation_family=e['family'],training_ready=False,model_test_allowed=False)
  active.append(public)
  if key in verified:core.append(public)
  control=dict(event_key=key,history_start_proposal_utc=start.isoformat(),forecast_episode_scope='first_dated_forecasting_reference_or_verified_platform_publication_through_resolution',forecast_start_anchor_verified=key in anchors,forecast_start_anchor_sha256=anchors[key]['source_payload_sha256'] if key in anchors else None,forecast_anchor_type=anchors[key]['anchor_type'] if key in anchors else None,earlier_background_start_proposal_utc=background_start.isoformat(),start_basis='source_bound_forecasting_episode_anchor' if key in anchors else 'first_recovered_question_reference_needs_provenance_review',event_onset_verified=key in onsets,onset_proof_sha256=onsets[key]['payload_sha256'] if key in onsets else None,operational_start_definition=onsets[key]['episode_start_definition'] if key in onsets else None,original_question_reference_utc=first.isoformat(),provider_resolution_or_deadline_utc=end.isoformat(),history_collection_end_exclusive_utc=scope_end.isoformat(),forecast_exclusion_at_or_after_utc=boundary.isoformat(),forecast_boundary_basis=basis,source_verified_label=key in verified,exact_first_public_resolution_time_verified=False,forecast_input_forbidden=True)
  controls.append(control)
  # Weekly cadence covers early/middle/late history; add final pre-boundary day and original reference if safe.
  cuts={start+dt.timedelta(seconds=1),max(start+dt.timedelta(seconds=1),boundary-dt.timedelta(days=1))}
  t=start+dt.timedelta(days=7)
  while t<boundary:cuts.add(t);t+=dt.timedelta(days=7)
  if start<first<boundary:cuts.add(first)
  ordered=sorted(t for t in cuts if start<t<boundary)
  if not ordered:control['no_supported_pre_resolution_window']=True;control['start_basis']='Source-bound forecasting reference retained, but it provides no usable pre-resolution checkpoint; recover earlier question publication or clarify timing.'
  gaps=[]
  for i,cut in enumerate(ordered):
   sf=[r for r in ss if capture(r)<cut];facts=[r for r in sf if r['kind']=='fact'];experts=[r for r in sf if r['kind']=='expert'];publics=[r for r in sf if r['kind']=='public'];cp=key+'@life-'+cut.strftime('%Y%m%dT%H%M%S')
   facts=applicable_sources(facts,cut,rules,'historical_fact_source_ids_to_withhold')
   experts=[dict(r) for r in applicable_sources(experts,cut,rules)];publics=[dict(r) for r in applicable_sources(publics,cut,rules)];totals=collections.Counter()
   for r in experts+publics:
    r.setdefault('independence_group',r.get('url','unknown-source'));r.setdefault('uncapped_weight',3.0 if r['kind']=='expert' else 1.0);totals[r['independence_group']]+=r['uncapped_weight']
   for r in experts+publics:r['argument_priority_weight']=r['uncapped_weight']*min(1.0,3.0/totals[r['independence_group']]) if totals[r['independence_group']] else 0.0
   def prompt_source(r):
    # Explicit whitelist: no label metadata, original overviews, histories or endpoint controls.
    return {k:r[k] for k in ['source_id','url','archive_url','capture_timestamp','payload_sha256','author','summary','published_argument','published_reasons','limits','limitations','counterarguments_and_limits','expertise_basis','kind','independence_group','uncapped_weight','argument_priority_weight','reported_probability','reported_event','exact_event_match_verified','probability_owner','reported_probability_is_consensus'] if k in r}
   blockers=['event_onset_and_target_availability_review_pending','first_decisive_signal_and_timezone_review_pending','narrative_coverage_not_certified','teacher_targets_missing','teacher_knowledge_cutoff_alignment_pending']
   if key not in verified:blockers.append('independent_label_adjudication_pending')
   if not facts:blockers.append('no_reviewed_facts_at_checkpoint')
   if not experts:blockers.append('no_reviewed_expert_argument_at_checkpoint')
   if not publics:blockers.append('no_reviewed_public_or_stakeholder_argument_at_checkpoint')
   packets.append(dict(checkpoint_id=cp,**public,information_cutoff_utc=cut.isoformat(),reason_weights_are_not_probability_estimates=True,observed_expert_consensus_probability=None,dated_crowd_proxies_not_exact_consensus=[dict(r,age_days=(cut-time(r['observed_at_utc'])).total_seconds()/86400) for r in proxies[key] if time(r['available_no_later_than_utc'])<cut],reviewed_factual_notes=[prompt_source(r) for r in facts],expert_opinions=[prompt_source(r) for r in experts],public_or_stakeholder_opinions=[prompt_source(r) for r in publics],blocking_reasons=blockers))
   plans.append(dict(checkpoint_id=cp,event_key=key,information_cutoff_utc=cut.isoformat(),sequence=i,source_versions_available=len({r['payload_sha256'] for r in sf}),reviewed_facts=len(facts),expert_arguments=len(experts),public_arguments=len(publics),collection_complete=False,forecast_input_forbidden=True))
  histories.append(dict(**control,question=e['question'],dated_crowd_proxy_history=proxies[key],reviewed_evidence_timeline=sorted(ss,key=lambda r:(r.get('publication_date_claim') or r.get('publication_date') or '9999',r['capture_timestamp'])),checkpoint_count=len(ordered),full_event_duration_covered=False,terminal_resolution_audit=(verified[key] if key in verified else dict(provider_reported_label=provider[key]['resolved_to'],provider_resolution_date=provider[key]['resolution_date'],source_verified=False) if key in provider else dict(provider_reported_status='finalized',source_verified=False)),terminal_outcome_artifact_reference='focused_label_adjudications_DO_NOT_PROMPT.json' if any(r['event_key']==key for r in read('lifecycle_v3/focused_label_adjudications_DO_NOT_PROMPT.json',[])) else 'label_adjudications_DO_NOT_PROMPT.json' if any(r['event_key']==key for r in read('lifecycle_v3/label_adjudications_DO_NOT_PROMPT.json',[])) else '../btf3/*label_adjudications_DO_NOT_PROMPT.json' if e['branch']=='btf3' else '../outcome_labels_DO_NOT_PROMPT.jsonl'))
 coverage_docs=read('lifecycle_v3/focused_coverage_audits_DO_NOT_PROMPT.json',[])
 for history in histories:history['coverage_audit_documents']=[d for d in coverage_docs if d['event_key']==history['event_key']]
 jsonl('active_questions_REVIEW_ONLY.jsonl',active);jsonl('verified_label_core_REVIEW_ONLY.jsonl',core);write('removed_events_DO_NOT_PROMPT.json',excluded);write('event_window_controls_DO_NOT_PROMPT.json',controls);jsonl('event_histories_DO_NOT_PROMPT.jsonl',histories);jsonl('checkpoint_plan_DO_NOT_PROMPT.jsonl',plans);jsonl('checkpoint_packets_REVIEW_ONLY.jsonl',packets);(OUT/'approved_training_export.jsonl').write_text('')
 status=dict(as_of_singapore='2026-11-19',source_inventory_events=len(inventory),active_events=len(active),active_btf3_events=sum(r['branch']=='btf3' for r in active),removed_events=len(excluded),removal_categories=dict(collections.Counter(r['removal_category'] for r in excluded)),source_verified_label_core_events=len(core),new_lifecycle_reviewed_factual_notes=len(read('lifecycle_v3/reviewed_fact_specs.json',[])),new_lifecycle_reviewed_arguments=len(read('lifecycle_v3/reviewed_opinion_specs.json',[])),lifecycle_checkpoint_candidates=len(packets),checkpoints_with_reviewed_facts=sum(bool(r['reviewed_factual_notes']) for r in packets),checkpoints_with_expert_arguments=sum(bool(r['expert_opinions']) for r in packets),events_with_verified_onset=sum(c['event_onset_verified'] for c in controls),events_with_certified_full_duration_coverage=0,approved_training_records=0,model_calls=0,inference_spend_usd=0,training_ready=False)
 write('STATUS.json',status)
 registry=read('ACTIVE_CORPUS.json');registry['status']='LIFECYCLE_V3_ACTIVE_RESEARCH_ONLY';registry['active_dataset']=dict(directory='lifecycle_v3',active_questions='lifecycle_v3/active_questions_REVIEW_ONLY.jsonl',input_candidate_file='lifecycle_v3/checkpoint_packets_REVIEW_ONLY.jsonl',approved_export='lifecycle_v3/approved_training_export.jsonl',status_file='lifecycle_v3/STATUS.json',readiness_report='lifecycle_v3/README.md',active_events=len(active),checkpoint_candidates=len(packets),approved_training_records=0);registry['previous_branches_are_frozen_audit_inputs_not_active_training_exports']=True;(DATA/'ACTIVE_CORPUS.json').write_text(json.dumps(registry,indent=2)+'\n')
 from audit_lifecycle_release import main as audit_release
 audit_release()
if __name__=='__main__':build()
