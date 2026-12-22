import json,re,collections
events=collections.defaultdict(list)
for x in map(json.loads,open('../inventory.jsonl')):
 if re.search('maryland|missouri|montana|carolina|navajo|epstein|ilhan|house-republican-leader',x['family']):events[x['event_key']].append(x)
