from check import events,json
from fetch import urls,re
from datetime import date,datetime
import calendar
rows=[]
def add(family,series,value,unit,period,day,proof):
 for key,items in events.items():
  if not items[0]['family'].startswith(family):continue
  if key.startswith('polymarket') and k=='engjune':continue
  pub=day.isoformat()+'T23:59:59Z'
  if not any(all(datetime.fromisoformat(pub)<datetime.fromisoformat(a[x]) for x in ['crowd_observed_at_utc','as_of_utc']) for a in items):continue
  rows.append(dict(event_key=key,series=series,value=value,unit=unit,period=period,published_by=pub,url=urls[k],proof=proof))
def match(pattern):return re.search(pattern,t,re.I)[0]
for k in urls:
 t=open(k+'.txt').read()
 if k.startswith(('empsit','cpi','gdp')):
  d=datetime.strptime(match(r'(?:Monday|Tuesday|Wednesday|Thursday|Friday), [a-z]+ \d+, 202[56]'),'%A, %B %d, %Y').date()
  p=f'2026-{d.month-1:02d}'
  if k.startswith('cpi'):
   s=match(r'The Consumer Price Index for All Urban Consumers .*?seasonally adjusted basis in [a-z]+')
   if k!='cpi0512':add('us-cpi','US CPI-U all items, seasonally adjusted monthly change',float(re.search(r'\d\.\d',s)[0])*(-1 if 'decreased' in s else 1),'%',p,d,s)
   if d.month<=8 and k!='cpi0610':
    s=match(r'all items less food and energy index rose .{3} percent over the year')
    add('us-core','US CPI-U excluding food and energy, 12-month change',float(re.search(r'\d\.\d',s)[0]),'%',p,d,s)
  elif k.startswith('empsit'):
   if k=='empsit0605':continue
   s=match(r'the unemployment rate [^,]{0,26}?\d\.\d percent')
   add('us-unem','US unemployment rate, seasonally adjusted U-3',float(re.search(r'\d\.\d',s)[0]),'%',p,d,s)
  elif k!='gdp1q25-3rd':
   s=match(r'Real gross domestic product .*?percent in the [a-z]+ quarter of \d{4}')
   add('us-real' if d.year==2026 else 'us-recess','US real GDP growth, '+{'adv':'advance','2nd':'second','3rd':'third'}[k[-3:]]+' estimate',float(re.search(r'\d\.\d',s)[0])*(-1 if 'decreased' in s else 1),'% SAAR',f'{d.year}Q{k[3]}',d,s)
 elif k.startswith('eng'):
  d=datetime.strptime(match(r'Published on \d+ [a-z]+ 2026'), 'Published on %d %B %Y').date()
  s=match(r'the Monetary Policy Committee (?:\(MPC\) )?voted .*?maintain Bank Rate at 3.75%')
  add('bank-of-eng','Bank of England MPC votes to maintain Bank Rate',9 if 'unanimously' in s else int(re.search('of ([0-9])',s)[1]),'votes out of 9',str(d),d,s)
 elif k.startswith('can'):
  d=date.fromisoformat('2026-'+k[3:])
  assert d.strftime('%B %-d, %Y') in t
  add('bank-of-can','Bank of Canada overnight target after decision',2.25,'%',str(d),d,match('The Bank of Canada today held its target for the overnight rate at 2.25%'))
 elif k.startswith('aus') and k!='aus05-05':
  d=date.fromisoformat('2026-'+k[3:])
  assert d.strftime('Date %-d %B %Y') in t
  s=match(r'At its meeting today, the Board decided to .*?per cent')
  add('rba','Reserve Bank of Australia cash rate target after decision',float(re.search(r'\d\.\d+',s)[0]),'%',str(d),d,s)
 elif k.startswith('mts'):
  m=int(k[-2:])
  s=match(r'Customs Duties [0-9,]+ [0-9,]+ [0-9,]+')
  d=date(2025,m+1,calendar.monthrange(2025,m+1)[1])
  add('us-tariff','US Treasury monthly net customs duties',int(s.split()[2].replace(',','')),'USD million',f'2025-{m:02d}',d,'Monthly Treasury Statement, receipts table, first column is current month. '+s)
assert max(len(a['proof']) for a in rows)<300
for filename,treasury in [('facts.jsonl',False),('treasury.jsonl',True)]:
 with open(filename,'w') as f:
  for a in rows:
   if ('treasury.gov' in a['url'])==treasury:print(json.dumps(a,ensure_ascii=False),file=f)
