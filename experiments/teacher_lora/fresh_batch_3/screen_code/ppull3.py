# Batch 3: same Polymarket event pull as batch 2 (both tag lists), volume floor 10k so the 20k and 10k pools come from one pull.
import json,urllib.request,time
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
import subprocess
def get(u):
    for i in range(6):
        r=subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0','-w','\n%{http_code}',u],capture_output=True,text=True)
        body,_,code=r.stdout.rpartition('\n')
        if code=='200': return json.loads(body)
        if code=='422': return None
        time.sleep(3*(i+1))
    return None
def _old(u):
    for i in range(8):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code==422: return None
            time.sleep(3*(i+1))
        except Exception: time.sleep(5)
    return None
tags=sorted(set(['politics','elections','economy','business','tech','science','world','geopolitics','culture','awards','courts','legal','ai','finance','economics','trade','movies','music','tv','companies','earnings','fed','health']+['pop-culture','entertainment','world-elections','global-elections','legal-cases','federal-government','international-affairs','economic-policy','us-politics','world-affairs','trump','trump-presidency','courts','scotus','congress','legislation','awards-season','oscars','emmys','tv-shows','movies','box-office','science-tech','space','pharma','fda','corporate','mergers','ipos','economic-data','jobs','inflation','housing','europe','asia','africa','latin-america','middle-east','canada','india','japan','france','italy','poland','hungary','czech','netherlands','portugal','ireland','scotland','romania','greece','philippines','indonesia','thailand','vietnam','pakistan','bangladesh','nigeria','kenya','south-africa','mexico','argentina','chile','ecuador','bolivia','venezuela','cuba','haiti']))
ev={}
for t in tags:
    off=0
    while True:
        d=get(f"https://gamma-api.polymarket.com/events?closed=true&limit=50&offset={off}&tag_slug={t}&end_date_min=2026-05-25T00:00:00Z&end_date_max=2026-12-15T00:00:00Z&volume_min=10000")
        if not d: break
        for e in d: ev.setdefault(e['id'],e).setdefault('_tags',[]).append(t)
        if len(d)<50: break
        off+=50; time.sleep(0.3)
    print(t,len(ev),flush=True)
json.dump(list(ev.values()),open('pm_events_10k.json','w'))
