import json,glob
base='../'
events={}
for a in map(json.loads, open(base+'inventory.jsonl')):
 if a['family'].startswith(('bank-','rba','us-real','us-unem','us-cpi','us-core','us-recess','us-tariff')):
  events.setdefault(a['event_key'],[]).append(a)
