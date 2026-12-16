import re
import html
from datetime import date, timedelta
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import sys

source = Path(__file__).resolve().parents[2] / "tech3/facts.jsonl"
facts = list(map(json.loads, source.read_text().splitlines()))
cache = Path(sys.argv[1])
cache.mkdir(exist_ok=True, parents=True)
urls = list(dict.fromkeys(f['url'].split('#')[0] for f in facts))


def fetch(url):
    path = cache / f'{urls.index(url)}.html'
    if not path.exists():
        result = subprocess.run(['curl', '-fsSL', '--max-time', '40', '--retry', '1', url], capture_output=True)
        if result.returncode:
            print(url, result.stderr)
            return b''
        path.write_bytes(result.stdout)
    return path.read_bytes()


with concurrent.futures.ThreadPoolExecutor(5) as pool:
    pages = dict(zip(urls, pool.map(fetch, urls)))



def clean(raw):
    visible = re.sub(r'<(script|style)\b.*?</\1>', ' ', raw, flags=re.S | re.I)
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', visible)).split())

# Quoted fragments transcribed from the cited documents. One source may
# corroborate several values and may be used by more than one event.
evidence = {
    (1, 5): ["By August 2025, just eight months later, our run-rate revenue reached over $5 billion"],
    (2, 14): ["Today, our run-rate revenue is $14 billion"],
    (2, 380): ["$30 billion in Series G funding led by GIC and Coatue, valuing Anthropic at $380 billion post-money"],
    (3, 30): ["Our run-rate revenue has now surpassed $30 billion"],
    (4, 2): ["serve the Department that adhere to our two narrow exceptions"],
    (5, 110): ["announcing $110B in new investment at a $730B pre-money valuation"],
    (6, 122): ["closed our latest funding round with $122 billion in committed capital at a post money valuation of $852 billion"],
    (6, 4.7): ["expanded our existing revolving credit facility to approximately $4.7 billion"],
    (7, 195): ["So far in 2026, SpaceX launched seven batches of Starlink satellites",
               "With those launches, it added 195 satellites to LEO"],
    (8, 512): ["SpaceX has flown 512 Starlink satellites to orbit in 2026"],
    (9, 12): ["takes off from Pad 2 at Starbase during the Flight 12 mission on May 22, 2026"],
    (10, 13): ["13th test flight", "13th Super Heavy-Starship rocket Friday", "5:51 p.m. EDT"],
    (11, 14): ["to begin the Starship Flight 14 mission", "on its first flight to orbit Monday"],
    (12, 75): ["Wednesday August 26, 2026", "CNET 's survey was conducted online by YouGov between August 13 and 17, polling 2,605 U.S. adults.",
               "75% are not interested in an Apple foldable device"],
}
evidence[6, 852] = evidence[6, 122]
modified = {
    7: "2026-02-01T21:05:02Z",
    8: "2026-02-27T17:32:32Z",
    9: "2026-05-27T19:14:03Z",
    10: "2026-08-04T16:06:10Z",
    11: "2026-10-01T20:49:29Z",
}


def check(f, index, raw):
    day = date.fromisoformat(f['period'])
    stamp = modified.get(index, (day + timedelta(days=1)).isoformat() + "T08:00:00Z")
    if f['published_by'] != stamp:
        return 'mismatch', f"Expected publication bound {stamp}"
    if not raw:
        return 'unavailable', "Download failed"
    if index == 0:
        anchor = day.strftime('%m-%d-%Y')
        header = day.strftime('## %B %-d, %Y') + ' {#' + anchor + '}'
        entry = raw.partition(header)[2].split('\n## ')[0]
        product = f['series'].split(' API ')[1].split(' version')[0]
        if product == 'Live' and f['value'] == 3.1:
            product = 'Flash Live'
        preview = f['proof'].endswith(' Preview.')
        name = f"Gemini {f['value']} {product}" + (' Preview' if preview else '')
        entry = ' '.join(entry.split())
        normalized = entry.replace('-', ' ').lower()
        if (f['url'].endswith('#' + anchor) and name.lower().replace('-', ' ') in normalized
                and re.search('Launched|Released', entry)
                and (preview or 'generally available (GA)' in entry)):
            return 'matched', f"{header} | {name}" + ('' if preview else ' generally available (GA)')
        return 'partial', f"Recheck {name} at {header}"
    text = clean(raw)
    quotes = list(evidence[index, f['value']])
    article = day + timedelta(days=int(index in (9, 10)))
    pattern = 'Published %b %-d, %Y' if index <= 4 else '%B %-d, %Y'
    quotes.insert(0, article.strftime(pattern))
    missing = [q for q in quotes if q not in text]
    if index in modified:
        tag = '"dateModified":"' + stamp.replace('Z', '+00:00') + '"'
        if tag not in raw:
            missing.append(tag)
        quotes.append(tag)
    if index in (10, 11):
        weekday = {10: 'Friday', 11: 'Monday'}[index]
        if day.strftime('%A') != weekday:
            return 'mismatch', f"Expected {weekday} launch"
        quotes.append(f"{weekday} = {day}")
    if missing:
        return 'partial', "Recheck missing fragments " + repr(missing)
    return 'matched', ' | '.join(quotes)


assert hashlib.sha256(source.read_bytes()).hexdigest() == '34c27d0216cb096694ff0ad035dd8bacb41a9580363f54780d74dd55d2290e53'
failed = False
for line, f in enumerate(facts, 1):
    url = f['url'].split('#')[0]
    data = pages[url]
    status, details = check(f, urls.index(url), data.decode())
    failed |= status != 'matched'
    print(json.dumps(dict(line=line, url=f['url'], value=f['value'], period=f['period'],
                          published_by=f['published_by'], status=status, details=details,
                          sha256=hashlib.sha256(data).hexdigest() if data else None)))
sys.exit(int(failed))
