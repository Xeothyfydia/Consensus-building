"""Capture public feeds now; never use these snapshots for earlier forecasts."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.request
import urllib.error

ROOT=Path(__file__).resolve().parent
SOURCES={
 'fed_monetary': 'https://www.federalreserve.gov/feeds/press_monetary.xml',
 'ecb_exchange_rates': 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml',
}

def main():
    now=dt.datetime.now(dt.timezone.utc)
    folder=ROOT/'data/prospective'/now.strftime('%Y%m%dT%H%M%S%fZ')
    folder.mkdir(parents=True,exist_ok=False)
    records=[]
    for name,url in SOURCES.items():
        row={'source':name,'url':url,'request_started_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
             'eligible_for_historical_packets':False,'review_required_before_forecasting':True}
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'Consensus-building research source capture'})
            with urllib.request.urlopen(request,timeout=30) as response:
                body=response.read(4*1024*1024+1)
                if len(body)>4*1024*1024:raise ValueError('source exceeds capture size bound')
                row.update(http_status=response.status,final_url=response.url,
                           response_headers={k:response.headers.get(k) for k in ['Date','Last-Modified','ETag','Content-Type']},
                           payload_sha256=hashlib.sha256(body).hexdigest(),payload_file=name+'.xml')
                (folder/(name+'.xml')).write_bytes(body)
        except urllib.error.HTTPError as exc:row.update(http_status=exc.code,error='HTTPError')
        except Exception as exc:row.update(error=type(exc).__name__)
        row['request_completed_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
        records.append(row)
    manifest={'capture_created_utc':now.isoformat(),'sources':records,
              'timestamp_limitations':'Local clock and publisher headers are not independent timestamp authentication. Hashes detect changed bytes, not when a publisher first published them.',
              'scope':'Public government monetary-policy feed and numeric exchange-rate data only. No model calls; no scheduler installed.'}
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(folder.relative_to(ROOT))
    for row in records:print(row['source'],row.get('http_status'),row.get('error','captured'))

if __name__=='__main__':main()
