"""Retrieve archived versions across each event episode. No live body becomes evidence.
Only URLs from outcome records may serve as leads; values/reasons never enter prompts.
All retrieved versions remain in the audit queue until body-level review.
"""
import argparse,datetime as dt,email.utils,json,re,shutil,urllib.parse
from pathlib import Path
import reconstruct_history as h
from build_lifecycle_dataset import time
ROOT=Path(__file__).resolve().parent;DATA=ROOT/'training_data';OUT=DATA/'lifecycle_v3'
def read(p,default=[]):return json.loads((DATA/p).read_text()) if (DATA/p).exists() else default
def rows(p):return [json.loads(s) for s in (DATA/p).read_text().splitlines()]
def focused_plan(plan,focus,include_shelved=False):
 if include_shelved or not focus:return plan
 allowed=set(focus['selected_event_keys']);return [r for r in plan if r['event_id'] in allowed]
def transient_failure(r):
 return any(a.get('http_status') in [429,500,502,503,504,None] for a in r.get('attempts',[])) and not r.get('review_payload_file')
def rate_limit_cooldown(records):
 limits=[]
 recovered=[time(r['checked_at']) for r in records if any(a.get('kind')=='wayback_available' and a.get('http_status')==200 and isinstance(a.get('availability_response'),dict) and 'archived_snapshots' in a['availability_response'] for a in r.get('attempts',[]))]
 latest_success=max(recovered) if recovered else None
 for r in records:
  for a in r.get('attempts',[]):
   if a.get('http_status')!=429:continue
   checked=time(r['checked_at']);until=checked+dt.timedelta(hours=1);header=a.get('retry_after')
   # A later successful explicit probe can clear our own precautionary pause.
   # It never cancels an actual Retry-After instruction from the server.
   if not header and latest_success and latest_success>checked:continue
   if header:
    try:
     proposed=checked+dt.timedelta(seconds=int(header)) if str(header).isdigit() else email.utils.parsedate_to_datetime(header).astimezone(dt.timezone.utc)
     until=max(until,proposed)
    except (ValueError,TypeError,OverflowError):pass
   limits.append(until)
 return max(limits) if limits else None
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=180);ap.add_argument('--event-prefix',help='Restrict new requests to this event ID prefix');ap.add_argument('--include-shelved',action='store_true',help='Explicitly expand collection beyond the focused batch');ap.add_argument('--retry-transient',action='store_true',help='Retry transient failures after the archive cooldown; preserve original attempts');ap.add_argument('--max-urls-per-event',type=int,default=3);args=ap.parse_args();controls=read('lifecycle_v3/event_window_controls_DO_NOT_PROMPT.json');core={r['event_key'] for r in rows('lifecycle_v3/verified_label_core_REVIEW_ONLY.jsonl')};facts=rows('btf3/reviewed_factual_notes.jsonl');opinions=rows('btf3/reviewed_opinions.jsonl');leads=[]
 for filename in ['remaining_outcome_acquisition_DO_NOT_PROMPT.json','followup_outcome_acquisition_DO_NOT_PROMPT.json','round2_outcome_acquisition_DO_NOT_PROMPT.json']:
  leads += [{k:r[k] for k in ['event_key','url']} for r in read('btf3/'+filename) if r.get('url')]
 for filename in ['court_label_adjudications_DO_NOT_PROMPT.json','other_label_adjudications_DO_NOT_PROMPT.json','extended_label_adjudications_DO_NOT_PROMPT.json','round2_label_adjudications_DO_NOT_PROMPT.json']:
  leads += [dict(event_key=r['event_key'],url=r['source_url']) for r in read('btf3/'+filename)]
 raw=read('btf3/reading_queue.json');excluded={(r['event_key'],r['payload_sha256']) for r in read('btf3/source_exclusions.json')+read('lifecycle_v3/source_review_decisions_DO_NOT_PROMPT.json')};questions={r['event_key']:r['question'] for r in rows('lifecycle_v3/active_questions_REVIEW_ONLY.jsonl')};history_sources={r['event_key']:r['reviewed_evidence_timeline'] for r in rows('lifecycle_v3/event_histories_DO_NOT_PROMPT.jsonl')};checkpoint_rows=rows('lifecycle_v3/checkpoint_plan_DO_NOT_PROMPT.jsonl');plan=[]
 for c in sorted(controls,key=lambda c:(c['event_key'] not in core,c['event_key'])):
  key=c['event_key'];cp=[r for r in checkpoint_rows if r['event_key']==key]
  if not cp:continue
  known=history_sources.get(key,[]);url=next((r['url'] for r in known if r['kind']=='fact'),None) or (known[0]['url'] if known else None)
  options=[]
  if key.startswith('btf3:'):
   terms=set(re.findall(r'[a-z]{4,}',questions[key].lower()))-{'will','before','after','between','july','june','with','that','their','this','from','state','court','supreme','government','issue','least','have'}
   options=[]
   for r in raw:
    if r['event_key']!=key or (key,r['payload_sha256']) in excluded:continue
    score=len(terms & set(re.findall(r'[a-z]{4,}',r['original_url'].lower())))
    if score>=1:options.append((score,r['original_url']))
   if options and not url:url=max(options)[1]
  # Initial/middle/final forecasts, not only the old provider checkpoint.
  selected=[cp[0],cp[len(cp)//2],cp[-1]]
  urls=[url] if url else [];domains={urllib.parse.urlsplit(url).netloc} if url else set()
  alternatives=[]
  for kind in ['expert','public','fact']:
   alternatives += [r['url'] for r in known if r['kind']==kind]
  alternatives += [u for _,u in sorted(options,reverse=True)]
  for u in alternatives:
   domain=urllib.parse.urlsplit(u).netloc
   if u in urls or domain in domains:continue
   urls.append(u);domains.add(domain)
   if len(urls)>=args.max_urls_per_event:break
  for u in urls[:args.max_urls_per_event]:
   for p in selected:plan.append(dict(event_id=key,original_url=u,forecast_cutoff_utc=p['information_cutoff_utc'],phase='early' if p==cp[0] else 'late' if p==cp[-1] else 'middle',discovery_origin='reviewed_or_keyword_ranked_URL_for_temporal_version_review_NOT_admitted'))
  late=time(cp[-1]['information_cutoff_utc']);candidates=[]
  for r in leads:
   if r['event_key']!=key:continue
   u=r['url'];m=re.search(r'/(202[56])[-/](\d{2})[-/](\d{2})',u)
   if m:
    try:day=time('-'.join(m.groups()))
    except ValueError:continue
    if day>=late:continue
    score=(day-time(c['history_start_proposal_utc'])).days
    if score<0:continue
   elif (m:=re.search(r'/(202[56])[-/](0[1-9]|1[0-2])/',u)):
    day=time('-'.join(m.groups())+'-01')
    if day>=late:continue
    score=(day-time(c['history_start_proposal_utc'])).days
    if score<0:continue
   elif any(x in u for x in ['bills.parliament.uk','materia/','procedure-file','dossier-legislatif']):score=1
   else:continue
   candidates.append((score,u))
  for _,u in sorted(set(candidates),reverse=True)[:1]:plan.append(dict(event_id=key,original_url=u,forecast_cutoff_utc=cp[-1]['information_cutoff_utc'],phase='late_new_source',discovery_origin='URL_only_discovery_from_adjudication_lead_NOT_source_content_or_label'))
 # Curator-discovered URLs receive explicit dated archive checks. Search text is never evidence.
 active_controls={c['event_key']:c for c in controls}
 for lead in read('lifecycle_v3/targeted_source_leads_DO_NOT_PROMPT.json'):
  c=active_controls.get(lead['event_id'])
  if not c:continue
  for cutoff in lead['requested_cutoffs']:
   if time(cutoff)>=time(c['forecast_exclusion_at_or_after_utc']):continue
   plan.append(dict(event_id=lead['event_id'],original_url=lead['original_url'],forecast_cutoff_utc=cutoff,phase='targeted_gap',discovery_origin=lead['discovery_origin']))
 # Existing reviewed sources from every branch receive temporal-version checks. New independent sources still require discovery and review.
 plan=list({(r['event_id'],h.canonical(r['original_url']),r['forecast_cutoff_utc']):r for r in plan}.values());plan=focused_plan(plan,read('lifecycle_v3/FOCUS_BATCH_DO_NOT_PROMPT.json',None),args.include_shelved);h.write(OUT/'archive_collection_plan_DO_NOT_PROMPT.json',plan)
 path=OUT/'archive_acquisition_DO_NOT_PROMPT.json';old=json.loads(path.read_text()) if path.exists() else [];done={(r['event_id'],h.canonical(r['original_url']),r['forecast_cutoff_utc']) for r in old if not args.retry_transient or not transient_failure(r)};todo=[r for r in plan if (r['event_id'],h.canonical(r['original_url']),r['forecast_cutoff_utc']) not in done and (not args.event_prefix or r['event_id'].startswith(args.event_prefix))][:args.limit]
 until=rate_limit_cooldown(old)
 if until and dt.datetime.now(dt.timezone.utc)<until:print('Archive rate-limit cooldown; no network requests until',until.isoformat(),flush=True);return
 print('Planned',len(plan),'already attempted',len(done),'this batch',len(todo),flush=True)
 def get(r):
  if shutil.disk_usage(ROOT).free<80*1024*1024:return dict(r,status='deferred_disk_reserve_not_an_archive_failure')
  return h.lookup(r)
 # Submit one request at a time so a 429 stops the batch without queued retries.
 for candidate in todo:
  r=get(candidate);old.append(r);h.write(path,old);print(r['event_id'],r['phase'],r['status'],flush=True)
  if any(a.get('http_status')==429 for a in r.get('attempts',[])):
   print('Archive rate limit reached; stopping collection with a minimum one-hour cooldown.',flush=True);break
 print('Recorded',len(old),'retrieved',sum(bool(r.get('review_payload_file')) for r in old),flush=True)
if __name__=='__main__':main()
