# Batch 3: settled Kalshi events per series (kept categories), closes from 2026-06-01. Event-level data only.
import json,time,os,hashlib,subprocess,datetime as dt,re
K='https://api.elections.kalshi.com/trade-api/v2'
def get(u,slp=0.9):
    f='kcache/'+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(f): return json.load(open(f))
    for i in range(40):
        r=subprocess.run(['curl','-s','-m','60','-w','\n%{http_code}','-H','Accept: application/json','-A','ConsensusBuildingResearch/1.0',u],capture_output=True,text=True)
        body,_,code=r.stdout.rpartition('\n')
        if code=='200':
            d=json.loads(body); json.dump(d,open(f,'w')); time.sleep(slp); return d
        if code in ('400','404'): return None
        time.sleep(min(60,3*(i+1)))
    raise RuntimeError('gave up '+u)
