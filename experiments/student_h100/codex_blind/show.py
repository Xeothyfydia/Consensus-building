from packets import *
import sys
a,b=map(int,sys.argv[1:])
seen={}
for i in range(a,b):
 r=v[i];t=clean(r); part=t.split('Timeline (oldest first):')[-1]
 bits=[]
 for x in part.splitlines():
  if not x.strip() or x=='HARD NUMBERS':continue
  x=re.sub(r'https?://\S+','',x)
  x=x.split('(published')[0].strip()
  if x not in seen:
   seen[x]=len(seen)
   print(seen[x],x[:150])
  bits.append(seen[x])
 if i==a or r['event_key']!=v[i-1]['event_key']:print('EVENT',i,t.split('Resolution criteria:')[-1][:85])
 print(i,r['as_of_utc'][:10],*bits)
