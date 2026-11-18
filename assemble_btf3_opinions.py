"""Offline, capture-bound opinion assembly. Never infers human odds from prose."""
import collections,datetime as dt,hashlib,json,math,re,unicodedata
from pathlib import Path
from btf3_payloads import readability_issues
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/btf3'

def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def time(s):
 x=dt.datetime.fromisoformat(s.replace('Z','+00:00'));return x.replace(tzinfo=dt.timezone.utc) if x.tzinfo is None else x.astimezone(dt.timezone.utc)
def main():
 events=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));bykey={e['event_key']:e for e in events}
 q=json.loads((OUT/'reading_queue.json').read_text()) if (OUT/'reading_queue.json').exists() else []
 path=OUT/'opinion_review_specs.json';specs=json.loads(path.read_text()) if path.exists() else []
 policy=json.loads((OUT/'opinion_weighting_policy.json').read_text());accepted=[];audit=[]
 exclusions=json.loads((OUT/'source_exclusions.json').read_text()) if (OUT/'source_exclusions.json').exists() else []
 excluded={(r['event_key'],r['payload_sha256']) for r in exclusions}
 for spec in specs:
  r=next((r for r in q if r['event_key']==spec['event_key'] and r['payload_sha256']==spec['payload_sha256'] and r['original_url']==spec['url']),None);errors=[]
  if (spec['event_key'],spec['payload_sha256']) in excluded:errors.append('Source explicitly excluded')
  if not r:errors.append('Exact reviewed version missing')
  else:
   if hashlib.sha256((ROOT/r['payload_file']).read_bytes()).hexdigest()!=spec['payload_sha256']:errors.append('Byte hash mismatch')
   capture=dt.datetime.strptime(r['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
   if capture>=time(bykey[spec['event_key']]['information_cutoff_utc']):errors.append('Capture after cutoff')
   raw_text=(ROOT/r['reading_file']).read_text();errors.extend(readability_issues(raw_text));text=norm(raw_text)
   if any(norm(x) not in text for x in spec['support_locators']):errors.append('Supporting main-body locator absent')
  base=policy['base_weights'].get(spec['tier'],0)
  for k in ['specificity','evidence_support']:
   if type(spec[k]) not in [int,float] or not math.isfinite(spec[k]) or not 0<=spec[k]<=1:errors.append('Invalid quality factor')
  audit.append({'event_key':spec['event_key'],'payload_sha256':spec['payload_sha256'],'errors':errors})
  if errors:continue
  accepted.append({'event_key':spec['event_key'],'source_id':'B'+spec['payload_sha256'][:14],'url':spec['url'],'archive_url':'https://web.archive.org/web/'+r['capture_timestamp']+'/'+spec['url'],'capture_timestamp':r['capture_timestamp'],'payload_sha256':spec['payload_sha256'],'kind':spec['kind'],'tier':spec['tier'],'author':spec['author'],'expertise_basis':spec['expertise_basis'],'published_argument':spec['published_argument'],'published_reasons':spec['published_reasons'],'counterarguments_and_limits':spec['limits'],'independence_group':spec['independence_group'],'base_weight':base,'specificity':spec['specificity'],'evidence_support':spec['evidence_support'],'uncapped_weight':base*spec['specificity']*spec['evidence_support'],'reported_exact_target_probability':None,'reviewer_kind':'AI-assisted curator, not independent human certification'})
 for e in events:
  sources=[s for s in accepted if s['event_key']==e['event_key']]
  totals=collections.Counter()
  for s in sources:totals[s['independence_group']]+=s['uncapped_weight']
  for s in sources:s['argument_priority_weight']=s['uncapped_weight']*min(1,3/totals[s['independence_group']]) if totals[s['independence_group']] else 0
  e['expert_opinions']=[s for s in sources if s['kind']=='expert']
  e['public_opinions']=[s for s in sources if s['kind']=='public']
  e['source_based_human_probability_consensus']=None
  e['reason_weights_are_not_probability_estimates']=True
  e['model_test_allowed']=False;e['training_ready']=False
 (OUT/'weighted_opinion_packets_REVIEW_ONLY.jsonl').write_text(''.join(json.dumps(e,ensure_ascii=False)+'\n' for e in events))
 (OUT/'reviewed_opinions.jsonl').write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in accepted))
 (OUT/'opinion_review_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
 summary={'events':len(events),'reviewed_opinions':len(accepted),'events_with_expert_arguments':sum(bool(e['expert_opinions']) for e in events),'events_with_public_arguments':sum(bool(e['public_opinions']) for e in events),'rejected_review_specs':sum(bool(r['errors']) for r in audit),'verified_numeric_human_consensus_events':0,'approved_training_events':0,'model_calls':0,'inference_spend_usd':0}
 (OUT/'OPINION_ASSEMBLY_STATUS.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
