"""E24 screen. Only contract metadata, no resolutions or forecasts."""
from calibration import DATA,rows,json,HERE
from datetime import datetime
import csv,re,sys,collections
def stamp(t):return datetime.fromisoformat(t.replace('Z','+00:00'))
data=json.load(open(DATA.parent/'multi_checkpoint_step2/platform_dates.json'))
val=[r for r in rows(DATA/'inputs.jsonl.gz') if r['split']=='validation']
with open(sys.argv[1]) as f:
    quotes={r['checkpoint_id']:r['crowd_observed_at_utc'] for r in map(json.loads,f) if r['split']=='validation'}
assert len(val)==len(quotes)==499
out=[]
for r in val:
    event=r['event_key']
    t=r['messages'][1]['content'].split('Timeline (oldest first)')[0].split('\nAs of')[0]
    q=t.split('Question: ')[1].splitlines()[0]
    start=data.get(event,{}).get('createdAt')
    tag='no_match'
    if re.search('market creation|market launch|this market opens|listing date',t,re.I):tag='creation_window'
    elif 'inception' in t:tag='explicit_calendar_window'
    elif 'no one leave' in q:tag='negative_option'
    elif 'next US x Iran' in q or 'Will JD Vance have' in q:tag='meeting_timing_review'
    elif re.search('listed candidate|listed individual|listed party|listed city',t,re.I):tag='generic_reference'
    quote=quotes[r['checkpoint_id']]
    if tag in ('creation_window','negative_option','meeting_timing_review','explicit_calendar_window'):
        assert start and stamp(start)<min(stamp(quote),stamp(r['as_of_utc']))
    out.append([r['checkpoint_id'],event,r['family'],q,tag,quote,start if tag!='no_match' else ''])
with open(HERE/'scope.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['checkpoint','event','family','question','screen','quote_time','platform_created_at'])
    w.writerows(out)
for tag,n in collections.Counter(r[4] for r in out).items():
    print(tag,n,len(set(r[1] for r in out if r[4]==tag)),len(set(r[2] for r in out if r[4]==tag)))
