"""One pass over additional web discoveries; skip every previously attempted URL."""
import concurrent.futures,json
from pathlib import Path
import reconstruct_history as h
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
def main():
 es=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));avoid=set()
 for path in (ROOT/'training_data').rglob('*acquisition.json'):
  try:
   rows=json.loads(path.read_text())
   if isinstance(rows,list):avoid.update(h.canonical(r['original_url']) for r in rows if isinstance(r,dict) and r.get('original_url'))
  except (ValueError,OSError):pass
 plan=[]
 for prefix,urls in json.loads((OUT/'supplemental_search_leads.json').read_text()).items():
  e=next(e for e in es if e['question_id'].startswith(prefix))
  for u in urls:
   if h.canonical(u) in avoid:continue
   avoid.add(h.canonical(u));plan.append(dict(event_id=e['event_key'],original_url=u,forecast_cutoff_utc=e['information_cutoff_utc'],discovery_origin='supplemental_web_search_2026-11-18',role_hint='unverified'))
 path=OUT/'supplemental_source_acquisition.json';records=json.loads(path.read_text()) if path.exists() else [];planpath=OUT/'supplemental_source_plan.json';oldplan=json.loads(planpath.read_text()) if planpath.exists() else [];merged={(r['event_id'],r['original_url']):r for r in oldplan+plan};h.write(planpath,list(merged.values()));print('requests',len(plan),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for r in pool.map(h.lookup,plan):records.append(r);h.write(path,records);print(r['event_id'],r['status'],flush=True)
if __name__=='__main__':main()
