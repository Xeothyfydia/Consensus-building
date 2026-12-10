"""Outcome-blind screening of original publisher timestamps and adjacent Yes observations."""
import json, gzip, sys, urllib.request, urllib.parse, time
from pathlib import Path
from datetime import datetime, timezone
from functools import lru_cache

here=Path(__file__).resolve().parent
root=here.parents[1]
sources=root/"experiments/validation_hard_numbers"
def rows(p): return list(map(json.loads,p.read_text().splitlines()))
def ts(s): return int(datetime.fromisoformat(s).timestamp())
def iso(t): return datetime.fromtimestamp(t,timezone.utc).isoformat()
def get(url):
    import subprocess
    proc = subprocess.run(["curl","-fsSL","--max-time","20",url],capture_output=True)
    if proc.returncode:
        raise OSError(proc.stderr.decode().strip())
    return json.loads(proc.stdout)
@lru_cache(None)
def history(event,t):
    venue,key=event.split(":",1)
    if venue=="polymarket":
        market=get("https://clob.polymarket.com/markets/"+key)
        assert market["condition_id"].lower()==key.lower()
        token,=[v["token_id"] for v in market["tokens"] if v["outcome"]=="Yes"]
        query=urllib.parse.urlencode(dict(market=token,startTs=t-3600,endTs=t+3600,fidelity=1))
        url="https://clob.polymarket.com/prices-history?"+query
        return [(r["t"],r["p"]) for r in get(url)["history"]],url
    if venue=="manifold":
        url="https://api.manifold.markets/v0/bets?"+urllib.parse.urlencode(dict(contractId=key,beforeTime=(t+3600)*1000,limit=1000))
        return [(r["createdTime"]/1000,r["probAfter"]) for r in get(url) if r["contractId"]==key and r.get("probAfter") is not None],url
    raise ValueError(venue)

canonical={r['checkpoint_id']:r for r in rows(Path(sys.argv[1])) if r['split']=='validation'}
with gzip.open(root/"experiments/teacher_cpu_preflight/inputs.jsonl.gz","rt") as f:
    prompts={r["checkpoint_id"]:r["messages"] for r in map(json.loads,f) if r["split"]=="validation"}
out=[]; audit=[]
for p in sorted(sources.rglob("evidence*.jsonl")):
    for r in rows(p):
        k=r['checkpoint_id']; c=canonical[k]
        for f in r['evidence']:
            url=f['source_url']
            if not any(x in url for x in ('www.bea.gov/news/','www.boj.or.jp/en/mopo/','www.swissinfo.ch/','www.snb.ch/en/publications/','agenciadenoticias.ibge.gov.br/','www.timesofisrael.com/toi-poll')):continue
            date=f['published_at_utc']
            if date.endswith('59Z'):continue
            t=ts(date)
            if not t<ts(c['crowd_observed_at_utc'])<=ts(c['as_of_utc']):continue
            try:
                prices,market_url=history(c['event_key'],t)
            except (OSError,KeyError,ValueError) as exc:
                audit.append(dict(id=k,event=c['event_key'],release=date,source=url,error=str(exc)))
                continue
            before=max((v for v in prices if t-3600<=v[0]<t),default=None)
            after=min((v for v in prices if t<v[0]<=t+3600 and v[0]<ts(c['crowd_observed_at_utc'])),default=None)
            record=dict(id=k,event=c['event_key'],release=date,source=url,history=market_url,before=before,after=after)
            audit.append(record)
            if before and after and k not in {v['id'] for v in out}:
                assert f['text'] in prompts[k][-1]['content']
                extra=f"YES price before publication ({iso(before[0])}): {before[1]}. YES price after publication ({iso(after[0])}): {after[1]}. Evidence publication: {date}. Other news could also affect this change."
                out.append(dict(**record,extra=extra,messages=prompts[k]))
(here/'screen.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in audit))
(here/'pairs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in out))
print(len(audit),len(out))
