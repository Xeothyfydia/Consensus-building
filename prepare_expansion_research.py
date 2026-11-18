"""Prepare archival research work, keeping outcome audits out of forecast inputs."""
import concurrent.futures
import datetime as dt
import json
import urllib.parse
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'
EXTRA={
'metaculus:43461':['https://www.who.int/news/item/07-05-2026-who-s-response-to-hantavirus-cases-linked-to-a-cruise-ship'],
'metaculus:43822':['https://www.mfa.is/news/article/2026-03-06-Government-proposes-referendum-on-whether-to-return-to-accession-talks-with-the-EU-/'],
'kalshi:KXCBDECISIONEU-26OCT29-H25':['https://www.ecb.europa.eu/press/press_conference/html/index.en.html'],
}

def main():
 rows=list(map(json.loads,(OUT/'independent_event_candidates.jsonl').read_text().splitlines()));bykey={r['event_key']:r for r in rows}
 rounds=json.loads((OUT/'pinned_rounds.json').read_text());packets=[]
 for r in rounds:
  for q in r['questions']:
   key=q['source']+':'+str(q['id']);e=bykey[key]
   packets.append({'event_key':key,'proposed_family':e['proposed_family'],'round':r['round'],'information_cutoff_utc':r['information_cutoff_utc'],'pinned_question_commit':r['commit_sha'],'question':q['question'],'background':q['background'],'rules':q['market_info_resolution_criteria'],'dated_market_value':q['freeze_datetime_value'],'market_value_observed_at':q['freeze_datetime'],'evidence_packet_complete':False,'generation_allowed':False,'timing_approved':False})
 (OUT/'checkpoint_research_stubs.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in packets))
 plans=[]
 for e in rows:
  cutoff=e['first_information_cutoff_utc'];prior=(dt.datetime.fromisoformat(cutoff)-dt.timedelta(seconds=1)).strftime('%Y%m%d%H%M%S')
  for url in sorted(set(e['question_linked_source_leads']+EXTRA.get(e['event_key'],[]))):
   if urllib.parse.urlsplit(url).hostname in ['metaculus.com','www.metaculus.com','polymarket.com','kalshi.com']:continue
   plans.append({'event_key':e['event_key'],'original_url':url,'strict_capture_before_utc':cutoff,'availability_api_url':'https://archive.org/wayback/available?'+urllib.parse.urlencode({'url':url,'timestamp':prior}),'status':'planned_not_evidence','review_required':['Verify capture strictly before cutoff.','Retrieve content-addressed archived payload.','Read main content and check publication/version dates.','Separate fact from forecast, record published reasons and source dependencies.']})
 (OUT/'archive_request_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
 # Small initial availability probe; closest snapshots can be AFTER requested time.
 probes=[next((r for r in plans if r['event_key']==key and host in r['original_url']),None) for key,host in [('metaculus:43461','who.int'),('metaculus:43822','mfa.is'),('metaculus:43491','ohr.int'),('metaculus:44553','reuters.com')]]
 def check(p):
  if not p:return None
  result=dict(p)
  try:
   with urllib.request.urlopen(p['availability_api_url'],timeout=20) as f:response=json.load(f)
   closest=response.get('archived_snapshots',{}).get('closest');result['availability_response']=response
   bound=dt.datetime.fromisoformat(p['strict_capture_before_utc']).strftime('%Y%m%d%H%M%S')
   result['status']='precutoff_capture_metadata_found_payload_review_pending' if closest and closest.get('available') and closest.get('timestamp','')<bound else 'no_eligible_capture_metadata'
  except Exception as e:result.update(status='availability_failed',error=type(e).__name__,details=str(e)[:160])
  result['source_admitted']=False
  return result
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:checks=list(pool.map(check,probes))
 (OUT/'initial_archive_probes.json').write_text(json.dumps(checks,indent=2)+'\n')
 print(json.dumps({'research_checkpoints':len(packets),'source_archive_requests_planned':len(plans),'probe_statuses':[r['status'] for r in checks if r],'admitted_sources':0},indent=2))
if __name__=='__main__':main()
