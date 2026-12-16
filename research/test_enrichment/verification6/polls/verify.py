"""Replay the checks against public pages. Output one result per input line."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import html
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path('/tmp/polls6')
CACHE.mkdir(exist_ok=True)


def download(name, url):
    p = CACHE / str(name)
    if '--cached' not in sys.argv or not p.exists():
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '45',
                                        '--retry', '1', url])
        p.write_bytes(data)
    return p


def clean(s):
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S | re.I)
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', s)).split())


def find(pattern, text):
    m = re.search(pattern, text, re.I)
    if not m:
        raise ValueError(f'Cannot locate {pattern}')
    return m[1]


def pdf(path):
    report = subprocess.check_output(['pdftotext', '-layout', path, '-'], text=True)
    info = subprocess.check_output(['pdfinfo', '-isodates', path], text=True)
    modified = find(r'ModDate:\s+(\S+)', info)
    share = find(r'Socialdemokraterna har ett väljarstöd på ([\d,]+) procent',
                 ' '.join(report.split()))
    if share not in report.split('Diagram 1:')[1].split('Annat')[0]:
        raise ValueError('Check diagram manually')
    return report.strip()[:10], share, modified


def check(i, row):
    path = download(i, row['url'])
    bound = datetime.fromisoformat(row['published_by'])
    notes = []
    incomplete = False
    if i <= 6:
        page = download(f'{i}a', row['proof'].split()[-1]).read_text()
        pub = find(r'"datePublished":"([^"]+)', page)
        day, share, modified = pdf(path)
        if day != pub[:10] or row['url'].split('/')[-1] not in page:
            raise ValueError('Review Novus archive link and report date')
        notes.append(f'Novus Diagram 1 and Socialdemokraterna text, PDF modified {modified}.')
        if datetime.fromisoformat(modified) > bound:
            incomplete = True
            notes.append('Cited PDF postdates bound.')
            if i == 3:
                url = row['url'].replace('-3.pdf', '.pdf')
                d, v, m = pdf(download('early.pdf', url))
                notes.append(f'Earlier PDF {url} dated {d}, S {v}%, modified {m}. '
                             'Original link availability unconfirmed.')
    else:
        page = path.read_text()
        if i <= 14:
            pub = find(r'<time datetime="([^"]+)', page)
            share = find(r'Curia Poll: Party Support .{0,100}?National ([\d.]+)%', clean(page))
            notes.append('Curia party support table, National. Date only.')
        elif i <= 28:
            pub = find(r'entry-date published" datetime="([^"]+)', page)
            mod = find(r'class="updated" datetime="([^"]+)', page)
            body = clean(page.split('class="entry-content"')[1].split('</article>')[0])[:1500]
            firm = find(r', ([^,]+) statewide', row['proof'])
            if firm.lower() not in body.lower():
                raise ValueError('Check pollster')
            share = find(r'Coalition(?!’s)[^%]{0,80}?(\d+)%', body)
            notes.append(f'{firm}, statewide Coalition primary. Updated {mod}.')
            if datetime.fromisoformat(mod) > bound:
                incomplete = True
                notes.append('Post-bound edit. Original wording unverified.')
            if i == 17:
                notes.append('Tracker reports two-week rolling averages.')
            if i == 25:
                notes.append('Body says “by 27%” for tied parties. Headline confirms 27.')
        else:
            pub = find(r'"datePublished":"([^"]+)', page)
            mod = find(r'"dateModified":"([^"]+)', page)
            body = clean(page)[:6000]
            if '40db' not in body.lower():
                raise ValueError('Check pollster')
            pattern = {32: r'populares suben y se colocan en un ',
                       34: r'PP, del [\d,]+% al '}.get(i, r'\bPP\b[^%]{0,85}?')
            share = find(pattern + r'(\d+,\d)%', body)
            incomplete = datetime.fromisoformat(mod) > bound
            notes.append(f'El País 40dB PP vote estimate. Updated {mod}.')
    observed = float(share.replace(',', '.'))
    expected_bound = datetime.fromisoformat(pub[:10] + 'T12:00:00+00:00') + timedelta(days=1)
    status = 'partial' if incomplete else 'matched'
    if (observed != row['value'] or row['unit'] != '%' or pub[:10] != row['period']
            or bound != expected_bound):
        status = 'mismatch'
    return status, f'{observed:g}% published {pub}. ' + ' '.join(notes)


def run(item):
    i, line = item
    row = json.loads(line)
    try:
        status, details = check(i, row)
    except (ValueError, IndexError, OSError, subprocess.CalledProcessError) as exc:
        status, details = 'unavailable', str(exc)
    return json.dumps(dict(line=i, url=row['url'], value=row['value'], status=status,
                           details=details), ensure_ascii=False)


if __name__ == '__main__':
    with ThreadPoolExecutor(6) as pool:
        for result in pool.map(run, enumerate((ROOT / 'polls2/facts.jsonl').read_text().splitlines(), 1)):
            print(result)
