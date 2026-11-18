"""Conservative later-checkpoint research. Timing audit is never a model input."""
import collections
import concurrent.futures
import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
import reconstruct_history as h
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

def main():
 events=list(map(json.loads,(OUT/'independent_event_candidates.jsonl').read_text().splitlines()))
 # Date-only audit: values are not used to select evidence or tune forecasts.
 dates={r['event_key']:r['resolution_date'] for r in map(json.loads,(ROOT/'training_data/outcome_labels_DO_NOT_PROMPT.jsonl').read_text().splitlines())}
 reviewed=json.loads((OUT/'outcome_crosschecks_DO_NOT_PROMPT.json').read_text())['reviews']
 for r in reviewed:dates[r['event_key']]=min(dates[r['event_key']],r['event_day_NOT_first_public_signal_timestamp'])
 stubs=list(map(json.loads,(OUT/'checkpoint_research_stubs.jsonl').read_text().splitlines()))
 screens=[];later={}
 for e in events:
  bound=dates[e['event_key']][:10]+'T00:00:00+00:00'
  safe=[r for r in stubs if r['event_key']==e['event_key'] and dt.datetime.fromisoformat(r['information_cutoff_utc'])<dt.datetime.fromisoformat(bound)]
  if safe:later[e['event_key']]=max(r['information_cutoff_utc'] for r in safe)
  screens.append({'event_key':e['event_key'],'conservative_exclusion_from_utc':bound,'eligible_checkpoint_cutoffs':[r['information_cutoff_utc'] for r in safe],'status':'conservative_date_screen_only','first_public_signal_verified':False,'training_approved':False})
 h.write(OUT/'timing_screen_AUDIT_ONLY.json',screens)
 discoveries=json.loads((OUT/'event_analyst_discovery.json').read_text())+json.loads((OUT/'targeted_analyst_discovery.json').read_text())
 byevent=collections.defaultdict(list)
 for d in discoveries:byevent[d['event_key']].extend(d['candidates'])
 queue=[]
 for e in events:
  cutoff=later.get(e['event_key'])
  if not cutoff or cutoff<=e['first_information_cutoff_utc']:continue
  chosen=[];seen=set()
  # Favor dated reporting between first and later checkpoints. No outcome values used.
  def order(c):
   m=re.search(r'/(20\d\d)[/-](\d\d)[/-](\d\d)',c['url']);date='-'.join(m.groups()) if m else ''
   return (0 if date and e['first_information_cutoff_utc'][:10]<=date<cutoff[:10] else 1)
  for c in sorted(byevent[e['event_key']],key=order):
   url=h.canonical(c['url']);host=urlsplit(url).hostname or ''
   if any(x in host for x in ['wikipedia','metaculus','polymarket','kalshi','facebook','youtube','x.com','reddit']):continue
   m=re.search(r'/(20\d\d)[/-](\d\d)[/-](\d\d)',url)
   if m and '-'.join(m.groups())>=cutoff[:10]:continue
   if host in seen:continue
   seen.add(host);chosen.append({'event_id':e['event_key'],'original_url':url,'forecast_cutoff_utc':cutoff,'discovery_origin':'later_checkpoint_research','discovery_title':c['title']})
   if len(chosen)>=3:break
  queue+=chosen
 path=OUT/'archive_acquisition.json';records=json.loads(path.read_text());done={(r['event_id'],r['original_url'],r['forecast_cutoff_utc']) for r in records};todo=[r for r in queue if (r['event_id'],r['original_url'],r['forecast_cutoff_utc']) not in done]
 h.write(OUT/'later_evidence_request_plan.json',queue);print('later requests',len(todo),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for r in pool.map(h.lookup,todo):records.append(r);h.write(path,records);print(r['event_id'],r['status'],flush=True)
if __name__=='__main__':main()
