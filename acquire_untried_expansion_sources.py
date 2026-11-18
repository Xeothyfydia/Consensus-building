"""Try only fresh relevant URLs; never repeat a previous failed URL.
Bounded requests convert unavailable sources into audit statuses, not run errors.
"""
import concurrent.futures
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit
import reconstruct_history as h
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

def main():
 path=OUT/'archive_acquisition.json';rows=json.loads(path.read_text());seen={r['original_url'] for r in rows}
 plan=json.loads((OUT/('followup_source_plan.json' if '--followup' in sys.argv else 'later_evidence_request_plan.json')).read_text())
 fresh=[r for r in plan if r['original_url'] not in seen and urlsplit(r['original_url']).hostname not in ['www.ft.com','www.washingtonpost.com']]
 h.write(OUT/('followup_untried_source_plan.json' if '--followup' in sys.argv else 'untried_source_plan.json'),fresh);print('fresh URLs',len(fresh),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for r in pool.map(h.lookup,fresh):rows.append(r);h.write(path,rows);print(r['event_id'],r['status'],flush=True)
if __name__=='__main__':main()
