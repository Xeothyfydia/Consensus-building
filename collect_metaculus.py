"""Bounded authenticated research retrieval. Set METACULUS_API_KEY in memory."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.request
import urllib.error

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data/acquisition'
LEDGER=DATA/'metaculus_request_ledger.json'

def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2)+'\n')

def main():
    key=os.environ['METACULUS_API_KEY']
    ledger=json.loads(LEDGER.read_text()) if LEDGER.exists() else []
    records=json.loads((DATA/'metaculus_authenticated_records.json').read_text()) if (DATA/'metaculus_authenticated_records.json').exists() else []
    events=json.loads((DATA/'workset.json').read_text())['events']
    rawdir=ROOT/'work/metaculus_authenticated'
    rawdir.mkdir(parents=True,exist_ok=True)
    for event in events:
        if event['source']!='metaculus':continue
        eid=event['id']
        for kind,path in [('post_history_request',f'posts/{eid}/?with_cp=true&include_cp_history=true'),('staff_comments',f'comments/?post={eid}&author_is_staff=true&limit=100&offset=0')]:
            today=dt.datetime.now(dt.timezone.utc).date().isoformat()
            # Reserve most of the user's daily quota; this ledger cannot count other clients.
            if sum(r['requested_at_utc'].startswith(today) for r in ledger)>=100:
                print('Local daily safety cap reached');break
            url='https://www.metaculus.com/api/'+path
            record={'event_id':eid,'kind':kind,'url':url,'requested_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'forecast_cutoff_utc':event['forecast_cutoff_utc'],'eligible_for_strict_archive_corpus':False}
            ledger.append(dict(record,status='attempt_started'))
            save(LEDGER,ledger) # count failed/time-out requests too
            request=urllib.request.Request(url,headers={'Authorization':'Token '+key,'Accept':'application/json'})
            try:
                with urllib.request.urlopen(request,timeout=30) as response:
                    body=response.read(16*1024*1024+1)
                    if len(body)>16*1024*1024:raise ValueError('Response too large')
                    obj=json.loads(body)
                    filename=eid+'_'+kind+'.json'
                    (rawdir/filename).write_bytes(body)
                    record.update(http_status=response.status,payload_sha256=hashlib.sha256(body).hexdigest(),raw_file='work/metaculus_authenticated/'+filename,response_keys=list(obj) if isinstance(obj,dict) else ['list'],retrieved_at_utc=dt.datetime.now(dt.timezone.utc).isoformat())
                    if kind.startswith('post'):
                        q=obj.get('question') or {}
                        record.update(title=obj.get('title'),published_at=obj.get('published_at'),edited_at=obj.get('edited_at'),question_keys=list(q),comment_count=obj.get('comment_count'))
                    else:record['pagination_complete']=not bool(obj.get('next')) if isinstance(obj,dict) else len(obj)<100
            except urllib.error.HTTPError as exc:record.update(http_status=exc.code,error='HTTPError')
            except Exception as exc:record.update(error=type(exc).__name__)
            ledger[-1].update(http_status=record.get('http_status'),status='completed',error=record.get('error'))
            save(LEDGER,ledger)
            records.append(record)
            save(DATA/'metaculus_authenticated_records.json',records)
            print(eid,kind,record.get('http_status'),flush=True)
            if record.get('http_status') in (401,403,429):return
            time.sleep(1)

if __name__=='__main__':main()
