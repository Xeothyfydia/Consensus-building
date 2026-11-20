"""Cache public Kalshi metadata/history for the simplified BTF-3 dataset. No keys."""
import argparse
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'work/simple_btf3'
API='https://api.elections.kalshi.com/trade-api/v2'
SERIES='''KXSENATETXR KXSENATEGAR KXSENATEIAD KXIAPRIMARY KXALPRIMARY KXSCPRIMARY KXDCDELD KXGOVNMNOMD KXGOVCAPRIMARYPARTY KXCAGOVPRIMARY1ST KXCAGOVNOM KXCOLOMBIAPRESR1 KXCOLOMBIA1R2 KXPERUPRES KXCBDECISIONJAPAN KXCBDISRAEL KXCBDECISIONKOREA KXCBDECISIONCANADA KXCBDECISIONEU KXCBDECISIONENGLAND KXCBDECISIONAUSTRALIA KXCBDECISIONINDIA KXCBDTURKEY KXCBDNORWAY KXCBDSWISS KXCBDCHILE KXCBDCOLOMBIA KXLEAVESTARMER KXWATSONRNC KXCHATRIEUSA KXWOLFORDLOPEZ KXTRUMPVSLAUGHTER KXBCCONLEAD KXCLARITYVOTE KXSENATEREC KXSAMSUNGSTRIKE KXUSCHINATRUCE KXMACHADOVENEZUELA KXLUTNICKOUT KXKASHOUT KXENTITYLIST KXSENEGALIMF KXPRESTALKXI KXSTARMERCABLEAVE KXWARSHNOM KXWARSHCONF KXFISAREAUTH KXGOVGANOMR KXSENATEALR KXSENATESCD KXCAGOVPRIMARY KXCOLOMBIAPRES KXPERUPRES2ND KXTXRUNOFFENDORSE'''.split()

def fetch(path,params=None):
    CACHE.mkdir(parents=True,exist_ok=True)
    url=API+path+('?' + urllib.parse.urlencode(params) if params else '')
    key=hashlib.sha256(url.encode()).hexdigest()
    dest=CACHE/(key+'.json');meta=CACHE/(key+'.meta.json')
    if dest.exists() and meta.exists():
        record=json.loads(meta.read_text())
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=record['sha256']:raise ValueError('Cache hash mismatch')
        return json.loads(dest.read_text()),record
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Consensus-building-research/1.0'})
        with urllib.request.urlopen(req,timeout=25) as r:raw=r.read(16000001)
        if len(raw)>16000000:raise ValueError('Response exceeds byte cap')
        data=json.loads(raw)
        record=dict(url=url,sha256=hashlib.sha256(raw).hexdigest(),cache_file=str(dest.relative_to(ROOT)),retrieved_at_utc=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat())
        dest.write_bytes(raw);meta.write_text(json.dumps(record,indent=2)+'\n')
        time.sleep(.15)
        return data,record
    except urllib.error.HTTPError as exc:
        # No retry or archive bypass for access denials/rate limits.
        raise RuntimeError(f'Public API returned HTTP {exc.code} for {path}') from None

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--series',nargs='+',default=SERIES);args=parser.parse_args()
    output=[];errors=[]
    for ticker in args.series:
        try:
            cursor=None;markets=[];proofs=[]
            for _ in range(5):
                params=dict(series_ticker=ticker,limit=100)
                if cursor:params['cursor']=cursor
                d,p=fetch('/historical/markets',params);markets+=d.get('markets',[]);proofs.append(p);cursor=d.get('cursor')
                if not cursor:break
            if cursor:raise ValueError('Pagination cap reached; do not treat partial list as complete')
            output.append(dict(series=ticker,markets=markets,provenance=proofs))
            print(ticker,len(markets),flush=True)
        except (RuntimeError,ValueError,OSError) as e:errors.append(dict(series=ticker,error=str(e)));print(ticker,str(e),flush=True)
    (CACHE/'market_inventory_DO_NOT_PROMPT.json').write_text(json.dumps(dict(series=output,errors=errors),indent=2)+'\n')

if __name__=='__main__':main()
