"""Fetch raw source bytes for the pending verification queue (run on a machine with internet).

Usage:
  export METACULUS_TOKEN=...          # never commit or paste the token
  python3 fetch_pending_sources.py    # writes ./pending_source_fetch/ and manifest.json
  zip -r pending_source_fetch.zip pending_source_fetch   # upload this to Claude

Saves exact response bytes, HTTP status, UTC fetch time and SHA-256 per URL.
Metaculus is limited to 1,000 requests/day; this uses about 15.
"""
import hashlib, json, os, sys, time, urllib.request, urllib.error, datetime as dt
from pathlib import Path

V = Path(__file__).resolve().parent / 'training_data/simple_forecasting_v1/verification'
OUT = Path('pending_source_fetch'); OUT.mkdir(exist_ok=True)
TOKEN = os.environ.get('METACULUS_TOKEN')

def targets():
    seen = set()
    pend = [json.loads(l) for l in (V/'pending_events_REVIEW_ONLY.jsonl').read_text().splitlines() if l.strip()]
    screen = json.loads((V/'PENDING_NATIVE_SCREEN_REVIEW_ONLY.json').read_text())
    by_key = {q['event_key']: q for q in screen['questions']}
    for p in pend:
        q = by_key.get(p['event_key'], {})
        urls = [q.get('native_url')] + list(q.get('followup_source_urls', []))
        k = p['event_key']
        if k.startswith('metaculus:'):
            n = k.split(':')[1]
            urls += [f'https://www.metaculus.com/api/posts/{n}/']
        if k.startswith('manifold:'):
            urls += [f'https://api.manifold.markets/v0/comments?contractId={k.split(":")[1]}&limit=100']
        for u in urls:
            if u and u not in seen:
                seen.add(u); yield k, u
    # extras named in the review notes
    for u in ['https://elections.alaska.gov/', 'https://clerk.house.gov/Members/ViewElectionInformation',
              'https://www.bechirot.gov.il/en/home/']:
        if u not in seen: yield 'extra', u

def fetch(url):
    headers = {'User-Agent': 'consensus-building-verifier/1.0'}
    if TOKEN and 'metaculus.com' in url:
        headers['Authorization'] = f'Token {TOKEN}'
    for attempt in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt == 0:
                time.sleep(int(e.headers.get('Retry-After', 10))); continue
            return e.code, e.read()
        except Exception as e:
            return 0, repr(e).encode()

manifest = []
for key, url in targets():
    status, body = fetch(url)
    h = hashlib.sha256(body).hexdigest()
    (OUT / f'{h}.bin').write_bytes(body)
    manifest.append(dict(event_key=key, url=url, status=status, sha256=h, bytes=len(body),
                         fetched_at_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    print(status, key, url[:90], file=sys.stderr)
    time.sleep(1.5)
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=1))
print(f'{len(manifest)} URLs fetched; ok={sum(1 for m in manifest if m["status"]==200)}')
