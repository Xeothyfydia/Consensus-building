from inspect_times import events
from pathlib import Path
from datetime import datetime as dt,timedelta
import json
urls=json.loads(Path('pollurls.json').read_text())
facts=[]
def add(prefix,series,day,value,url,proof,unit='%'):
 k=next(k for k in events if prefix in k)
 when=dt.fromisoformat('2026-'+day+'T12:00:00+00:00')+timedelta(days=1)
 assert any(when<dt.fromisoformat(c['crowd_observed_at_utc']) and when+timedelta(days=1)<=dt.fromisoformat(c['as_of_utc']) for c in events[k])
 facts.append(dict(event_key=k,series=series,value=value,unit=unit,period='2026-'+day,published_by=when.isoformat(),url=urls.get(url,url),proof=proof))
for k,date,value,proof in [
 ('nco11','03-16',43,'Public Policy Polling, Supreme Court, Earls 43 to Stevens 40.'),
 ('nco10','03-26',40.6,'Carolina Journal Poll, Supreme Court, Earls 40.6% to Stevens 38%.'),
 ('nco7','05-14',41.3,'Carolina Journal Poll, Supreme Court, Earls 41.3% to Stevens 35.6%. The article misspells her first name as Antia.'),
 ('nco6','06-23',40,'Catawba College and YouGov, Supreme Court, Earls 40 to Stevens 35.'),
 ('nco5','07-13',44,'Public Policy Polling, Supreme Court, Earls 44 to Stevens 42.'),
 ('nco3','09-17',47,'Carolina Journal, Supreme Court, Earls 47% to Stevens 36%.'),
 ('nco1','09-30',44,'Catawba College and YouGov, Supreme Court, Earls 44% to Stevens 36%.')]:
 add('KXNCCOURT','North Carolina Supreme Court poll, Anita Earls support',date,value,k,proof)
for k,date,value,proof in [
 ('mdo3','09-22',28,'The Banner, survey of 600 likely voters, 28% support the redistricting question, 31% undecided.'),
 ('mdo2','09-24',40,'The Banner, second poll of 600 likely voters, 40% would vote for the amendment.'),
 ('mdo1','10-07',25,'UMBC Poll, Question 3 congressional redistricting amendment, likely voters, plain language question, For 25 percent and Against 53 percent.')]:
 add('KXMDQUESTION','Maryland Question 3 poll, support',date,value,k,proof)
add('KXMOPROPA','Missouri SLU/YouGov poll, support for new congressional map','03-17',41,'https://www.slu.edu/news/2026/march/slu-poll.php','SLU March 17 poll release, 41% support the new map, 15% unsure. This item asked about the map and did not use ballot wording.')
add('KXMOPROPA','Missouri SLU/YouGov poll, support for new congressional map','09-10',35,'https://www.slu.edu/news/2026/september/slu-poll.php','August SLU poll, Redistricting Referendum (House Bill 1), likely voters, 35% Yes, 32% No and 33% Not sure. Release date at https://www.slu.edu/news/2026/september/slu-poll.php')
mt=json.loads(Path('mt').read_text())[0]
for name,val in [('Amy Eddy',520753),('Wilson',541531)]:
 assert f'{val:,}' in mt['content']['rendered']
 add('KXMTCOURT','Montana Supreme Court, '+name+' contributions from Montana','09-25',val,mt['link'],'Montana Free Press September 25, paragraph comparing Montana contributions, $541,531 for Wilson and $520,753 for Eddy. Last modified September 29, used for availability.','USD')
 facts[-1]['published_by']='2026-09-30T12:00:00+00:00'
signatures=json.loads(Path('petition_rows.json').read_text())
assert [n for n,d in signatures]==list(range(1,217))
for d in sorted({d for n,d in signatures}):
 high=max(n for n,date in signatures if d==date)
 add('KXEFTA2','US House Discharge Petition 27, last listed signature number by signing date',d[:5].replace('/','-'),high,'https://clerk.house.gov/DischargePetition/2026083127',f'Clerk, H.Res. 1430, signed date {d}, last No. {high}. Rule XV clause 2(b) requires daily public inspection of cumulative lists, House Manual p. 722 https://www.govinfo.gov/content/pkg/HMAN-119/pdf/HMAN-119-houserules.pdf . Dated roster, not a separately archived daily snapshot.','signatures')
Path('facts.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in facts))
