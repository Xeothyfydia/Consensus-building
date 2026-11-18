"""BTF-3 research corpus: outcome-blind selection, attributed overviews, safe source index.
Requires duckdb from requirements-btf3.txt. No inference or credential use.
"""
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.request
import duckdb
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/btf3'
CACHE=ROOT/'work/btf3'
REVISION='dab8b6c08757dbfcd72a94e85908bd726e8f1a40'
FILES={'btf3_binary_questions_and_forecasts.parquet':'19426148d7445c09af212fd7d92a97b030885f847cedbf1032d63e02211bba7f','scraped_pages.parquet':'61115180017786a0f601edfa0f77b19bbfc622d9adaeb6325590a9833c006f11'}
FIELDS=['question_id','question','resolution_criteria','background','present_date','date_cutoff_start','date_cutoff_end','expected_resolution_date']

def write(path,obj):path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def jsonl(path,rows):path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
def timestamp(s):
 value=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
 return value.replace(tzinfo=dt.timezone.utc) if value.tzinfo is None else value.astimezone(dt.timezone.utc)
def cluster(spec,q):
 if 'U.S. Supreme Court' in q:return 'us-supreme-court-2026-term'
 if spec['region']=='India' and 'Supreme Court' in q:return 'india-supreme-court-2026'
 if spec['topic']=='legislation':return spec['region'].lower().replace(' ','-')+'-legislature-2026'
 if spec['region']=='Somalia':return 'somalia-federal-state-politics-2026'
 return spec['family']

def main():
 OUT.mkdir(exist_ok=True);CACHE.mkdir(parents=True,exist_ok=True)
 manifest=[]
 for filename,expected in FILES.items():
  path=CACHE/filename
  hasher=hashlib.sha256()
  with path.open('rb') as f:
   while b:=f.read(1024*1024):hasher.update(b)
  if hasher.hexdigest()!=expected:raise ValueError('Dataset file hash mismatch')
  manifest.append({'file':filename,'sha256':expected,'bytes':path.stat().st_size,'publisher_revision':REVISION})
 specs=json.loads((OUT/'selection_decisions.json').read_text());ids={s['question_id'] for s in specs}
 if len(ids)<100:raise ValueError('Need at least 100 distinct selected questions')
 con=duckdb.connect();con.execute("SET memory_limit='1GB'");con.execute("SET TimeZone='UTC'")
 rows=con.execute('SELECT '+','.join(FIELDS)+' FROM read_parquet(?)',[str(CACHE/'btf3_binary_questions_and_forecasts.parquet')]).fetchall()
 byid={r[0]:dict(zip(FIELDS,r)) for r in rows};selected=[];query_rows=[]
 for spec in specs:
  q=byid[spec['question_id']]
  if q['question']!=spec['selected_question']:raise ValueError('Question changed under selected ID')
  cutoff=timestamp(q['present_date']).isoformat();gap=(timestamp(q['expected_resolution_date'])-timestamp(q['present_date'])).total_seconds()/86400
  item={'event_key':'btf3:'+q['question_id'],'question_id':q['question_id'],'family':'btf3:'+spec['family'],'correlation_cluster':cluster(spec,q['question']),'region':spec['region'],'topic':spec['topic'],'question':q['question'],'resolution_criteria':q['resolution_criteria'],'dataset_overview':q['background'],'overview_provenance':{'provider':'FutureSearch BTF-3','revision':REVISION,'field':'background','claimed_as_of':q['present_date'],'independently_reconstructed':False,'license':'CC-BY-NC-4.0'},'information_cutoff_utc':cutoff,'dataset_date_cutoff_start':q['date_cutoff_start'],'dataset_date_cutoff_end_NOT_used_as_forecast_cutoff':q['date_cutoff_end'],'timezone_assumption':'Naive present_date interpreted as UTC; independent temporal review pending.','expected_resolution_date':q['expected_resolution_date'],'horizon_days':gap,'partition':'train_candidate','selection_basis':'Manual politics/current-affairs target-family selection, prioritizing May 29 and May 16 present dates. No outcome or SOTA fields used.','model_test_allowed':False,'training_ready':False,'human_consensus_probability':None,'dataset_ai_baseline_is_not_human_consensus':True,'expert_opinions':[],'public_opinions':[],'remaining_gates':['Independently audit outcome, exact target and first decisive public signal.','Review historical overview sources and timing.','Retrieve and review expert and public arguments.','Match human consensus to exact question and date before an anchored revision experiment.','Review cross-dataset family overlap; selected BTF-3 rows are training research, not untouched evaluation.']}
  selected.append(item);query_rows.append({'question_id':q['question_id'],'cutoff':cutoff,'window_start':q['date_cutoff_start'],'keywords':spec['keywords']})
 jsonl(OUT/'selected_event_packets_REVIEW_ONLY.jsonl',selected)
 write(CACHE/'selected_query_keys.json',query_rows)
 # URL index does NOT supply contents. All classifications are review-queue hints.
 expert='csis\\.org|chathamhouse\\.org|carnegie|brookings\\.edu|cfr\\.org|rusi\\.org|ecfr\\.eu|crisisgroup\\.org|bruegel|piie\\.com|imf\\.org|ifs\\.org|whitecase\\.com|gtlaw\\.com|lawfare|justsecurity|scotusblog|verfassungsblog|europeanlawblog|mofo\\.com|mayerbrown|sidley|ropesgray|swp-berlin|niskanencenter'
 public='reddit\\.com|substack\\.com|medium\\.com|bsky\\.app|mastodon|news\\.ycombinator|(^|/)x\\.com|twitter\\.com|blog\\.'
 official='\\.gov(/|\\.)|\\.gov\\.|gov\\.uk|europa\\.eu|un\\.org|who\\.int|parliament|congress\\.gov'
 sql="""WITH matched AS (
 SELECT p.question_id,p.url,p.date_scraped,k.cutoff,k.window_start,k.keywords,
 regexp_extract(lower(p.url),'https?://([^/]+)',1) AS host,
 CASE WHEN regexp_matches(lower(p.url),?) THEN 'expert_lead_unverified'
 WHEN regexp_matches(lower(p.url),?) THEN 'official_lead_unverified'
 WHEN regexp_matches(lower(p.url),?) THEN 'public_lead_unverified'
 ELSE 'reporting_lead_unverified' END AS role_hint,
 CASE WHEN regexp_matches(lower(p.url),'(^|[^a-z0-9])('||k.keywords||')([^a-z0-9]|$)') THEN 10 ELSE 0 END AS topic_url_score
 FROM read_parquet(?) p JOIN read_json_auto(?) k USING(question_id)
 WHERE try_cast(p.date_scraped AS TIMESTAMPTZ)<cast(k.cutoff AS TIMESTAMPTZ)
 AND try_cast(p.date_scraped AS TIMESTAMPTZ)>=cast(k.window_start AS TIMESTAMPTZ)
 ), hosts AS (
 SELECT *,row_number() OVER(PARTITION BY question_id,role_hint,host ORDER BY topic_url_score DESC,date_scraped DESC,url) AS host_rank FROM matched
 ), ranked AS (
 SELECT *,row_number() OVER(PARTITION BY question_id,role_hint ORDER BY topic_url_score DESC,date_scraped DESC,url) AS role_rank FROM hosts WHERE host_rank=1
 ) SELECT question_id,url,date_scraped,cast(cutoff AS VARCHAR) AS cutoff,role_hint,topic_url_score,host FROM ranked WHERE role_rank<=3 ORDER BY question_id,role_hint,role_rank"""
 res=con.execute(sql,[expert,official,public,str(CACHE/'scraped_pages.parquet'),str(CACHE/'selected_query_keys.json')]);names=[x[0] for x in res.description]
 leads=[dict(zip(names,r)) for r in res.fetchall()]
 for r in leads:r.update(event_key='btf3:'+r['question_id'],provider_capture_metadata_only=True,historical_body_retrieved=False,expertise_verified=False,opinion_admitted=False)
 jsonl(OUT/'source_leads_REVIEW_QUEUE.jsonl',leads)
 # Outcome export is isolated and occurs only after question selection/packet files are frozen.
 frozen_hash=hashlib.sha256((OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_bytes()).hexdigest()
 label_rows=con.execute('SELECT question_id,resolution,resolution_explanation,expected_resolution_date FROM read_parquet(?)',[str(CACHE/'btf3_binary_questions_and_forecasts.parquet')]).fetchall()
 labels=[{'event_key':'btf3:'+qid,'resolution':y,'resolution_explanation':explanation,'expected_resolution_date':day,'provider':'FutureSearch BTF-3','provider_revision':REVISION,'independent_outcome_audit':'pending','forecast_input_forbidden':True} for qid,y,explanation,day in label_rows if qid in ids]
 if any(r['resolution'] not in [0.,1.] for r in labels):raise ValueError('Nonbinary label in selected binary track')
 jsonl(OUT/'outcomes_DO_NOT_PROMPT.jsonl',labels)
 if hashlib.sha256((OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_bytes()).hexdigest()!=frozen_hash:raise ValueError('Packet changed during label export')
 prior_cohort=list(map(json.loads,(ROOT/'training_data/cohort.jsonl').read_text().splitlines()))
 expansion=list(map(json.loads,(ROOT/'training_data/expansion/independent_event_candidates.jsonl').read_text().splitlines()))
 direct=json.loads((ROOT/'training_data/expansion/direct_platform_candidates_DO_NOT_PROMPT.json').read_text())['candidates']
 inventory=[{'event_key':r['event_key'],'question':r['question'],'status':'legacy_research_candidate_not_training_approved'} for r in prior_cohort+expansion+direct]
 inventory += [{'event_key':r['event_key'],'question':r['question'],'status':'btf3_research_candidate_not_training_approved'} for r in selected]
 unique={r['event_key']:r for r in inventory};jsonl(OUT/'combined_research_event_inventory.jsonl',list(unique.values()))
 report={'selected_btf3_events':len(selected),'distinct_target_families':len({r['family'] for r in selected}),'broader_correlation_clusters':len({r['correlation_cluster'] for r in selected}),'combined_research_inventory_events_by_id':len(unique),'cross_dataset_semantic_deduplication':'pending; different IDs are not proof of different underlying events','present_day_counts':dict(collections.Counter(r['information_cutoff_utc'][:10] for r in selected)),'region_counts':dict(collections.Counter(r['region'] for r in selected)),'topic_counts':dict(collections.Counter(r['topic'] for r in selected)),'source_leads':len(leads),'expert_source_leads':sum(r['role_hint']=='expert_lead_unverified' for r in leads),'public_source_leads':sum(r['role_hint']=='public_lead_unverified' for r in leads),'events_with_expert_leads':len({r['question_id'] for r in leads if r['role_hint']=='expert_lead_unverified'}),'events_with_public_leads':len({r['question_id'] for r in leads if r['role_hint']=='public_lead_unverified'}),'overview_source':'Provider background field, retained with attribution; independent audit pending.','selected_packets_sha256_before_label_export':frozen_hash,'sota_fields_exported_to_forecast_packets':False,'approved_training_events':0,'model_calls':0,'inference_spend_usd':0,'license':'CC-BY-NC-4.0','dataset_url':'https://huggingface.co/datasets/futuresearch-ai/BTF-3','revision':REVISION,'file_provenance':manifest,'duckdb_version':duckdb.__version__}
 write(OUT/'BUILD_STATUS.json',report);print(json.dumps({k:v for k,v in report.items() if k not in ['region_counts','topic_counts','file_provenance']},indent=2))
if __name__=='__main__':main()
