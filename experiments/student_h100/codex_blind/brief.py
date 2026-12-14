from packets import *
import sys
a,b=map(int,sys.argv[1:3])
seen={}
for i in range(a,b):
 r=v[i]; t=clean(r)
 bits=[]
 for x in t.split('Timeline (oldest first):')[-1].splitlines():
  if not x.strip() or x=='HARD NUMBERS':continue
  x=x.split('(published')[0].strip()
  if re.match(r'- 20\d\d-',x) and not re.search(sys.argv[3] if len(sys.argv)>3 else 'NEVER',x,re.I):continue
  if x not in seen:
   seen[x]=len(seen)
   print('x',seen[x],x[:190])
  bits.append(seen[x])
 if i==a or r['event_key']!=v[i-1]['event_key']:print('\n',i,end=' ')
 print(r['as_of_utc'][5:10]+':'+','.join(map(str,bits)),end=' ')
print()
