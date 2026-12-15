"""Rebuild held-out numeric evidence from public sources without opening labels."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
from hashlib import sha256
from html import unescape
from pathlib import Path
import argparse
import json
import re
import subprocess
import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'training_data/multi_checkpoint_v1/test_extension'
parse = datetime.fromisoformat


def read(batch, name):
    path = BASE / f'batch{batch}_{name}.jsonl'
    return [json.loads(line) for line in path.read_text().splitlines()]


def fetch(item):
    key, url = item
    p = args.cache / key
    header = p.with_suffix('.hdr')
    if not args.offline:
        subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '60',
                        url, '-o', p, '-D', header], check=True)
    return key, p


def pdf(path):
    return subprocess.check_output(['pdftotext', '-layout', path, '-'], text=True)


def hurricane(path, key, day):
    printed = f'{day.day} {day:%B %Y}'
    if key in ('hur26-01', 'hur26-04', 'hur26-06', 'hur26-07'):
        text = pdf(path)
        assert f'as of {printed}' in text
        # April, June, July, August forecast columns, then observed and remaining.
        col = ['hur26-01', 'hur26-04', 'hur26-06', 'hur26-07'].index(key)
        rows = {}
        for name, normal in [('Named Storms', '14.4'), ('Hurricanes', '7.2'),
                             ('Major Hurricanes', '3.2'), ('Hurricane Days', '27.0')]:
            line = next(l for l in text.splitlines() if l.strip().startswith(name)
                        and f'({normal})' in l)
            rows[name] = list(map(int, line.split(f'({normal})')[1].split()))
        ns, h, mh, hd = rows.values()
        assert ns == [13, 11, 9, 9][:col+1] + [[], [], [1, 8], [2, 7]][col]
        assert h == [6, 5, 4, 4][:col+1] + ([0, 4] if col >= 2 else [])
        assert mh[0] == 2
        return {'CSU_season_forecast_hurricane_days': hd[col],
                'CSU_season_forecast_major_hurricane_days': major_days(text, col)}
    text = ' '.join(unescape(re.sub('<[^>]+>', '', path.read_bytes().decode(
        'utf8', errors='replace'))).split())
    assert printed in text
    if key == 'hur26-03':
        for phrase in ['70% probability for each range', '8-14 named storms',
                       '3-6 are expected to become hurricanes',
                       '1-3 of those are forecast to become major hurricanes',
                       '55% chance for a below-normal season',
                       '35% chance of a near-normal season',
                       '10% chance for an above-normal season']:
            assert phrase in text, phrase
        return {'NOAA_season_percent_below_near_above_normal': [55, 35, 10],
                'NOAA_each_activity_range_probability_percent': 70}
    if key == 'hur26-02':
        assert '82% chance in May-July 2026' in text
    if key == 'hur26-05':
        assert 'El Niño conditions developed over the past month' in text
        assert '63% chance of a very strong El Niño during November-January' in text
    if key == 'aug':
        assert 'July Niño index values were +1.4°C in Niño-3.4' in text
        return {'CPC_July_monthly_Nino3.4_degC': 1.4}
    value = re.search(r'weekly Niño-3.4 index value was ([+0-9.]+)°C', text)
    return {'CPC_latest_weekly_Nino3.4_degC': float(value[1])}


def major_days(text, col):
    line = next(l for l in text.splitlines() if l.strip().startswith('Major Hurricane Days')
                and '(7.4)' in l)
    return int(line.split('(7.4)')[1].split()[col])


def extract(batch, key, path, old):
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    if old:
        assert digest == old['raw_source_sha256']
    observed = None
    if batch == 1:
        day = date.fromisoformat(old['publication_date'] if old else
                                 {'jul': '2026-07-09', 'aug': '2026-08-13'}[key])
        extra = hurricane(path, key, day)
    if batch == 2:
        observed = datetime.strptime(key[5:], '%Y%m%d').date()
        day = observed + timedelta(days=2)
        text = ' '.join(pdf(path).split())
        assert f'{observed:%B} {observed.day}, 2026' in text and 'Arizona' in text
        assert f'Released Thursday, {day:%b}. {day.day}, 2026' in text
        assert 'None D0-D4 D1-D4 D2-D4 D3-D4 D4' in text
        vals = text.split('Current ')[1].split()[:6]
        if old:
            assert re.findall(r'([0-9.]+)%', old['text']) == vals[3:]
        extra = dict(zip(['none_pct', 'D0_or_worse_pct', 'D1_or_worse_pct',
                          'D2_or_worse_pct', 'D3_or_worse_pct', 'D4_pct'][:3 if old else 6],
                         map(float, vals)))
    if batch == 3:
        observed = datetime.strptime(key[6:], '%Y%j').date()
        with h5py.File(path) as grid:
            assert grid.attrs['time_coverage_start'].decode()[:10] == str(observed)
            created = parse(grid.attrs['date_created'].decode())
            ice = grid['sea_ice_extent']
            i = ice.attrs['flag_meanings'].split().index(b'sea_ice')
            count = int(np.count_nonzero(ice[:] == ice.attrs['flag_values'][i]))
        header = path.with_suffix('.hdr').read_text()
        stamp = parsedate_to_datetime(re.findall('(?im)^last-modified: (.+)', header)[-1])
        assert created <= stamp
        day = stamp.date()
        if old:
            assert count == old['ice_class_grid_cells'] and f'{count:,}' in old['text']
        extra = {} if old else {'MASIE_4km_sea_ice_class_cells': count}
    else:
        stamp = parse(f'{day}T00:00:00+00:00') + timedelta(days=1)
    if old:
        assert str(day) == old['publication_date']
        assert parse(old['available_by_utc']) == stamp
        if observed:
            assert str(observed) == old['observed']
    # Allow the entire issue date worldwide, or one day for grid dissemination.
    guard = stamp + timedelta(hours=24 if batch == 3 else 12)
    return dict(publication_date=str(day), source_time_proxy_utc=stamp.isoformat(),
                eligible_after_utc=guard.isoformat(), raw_source_sha256=digest,
                observed=str(observed) if observed else None, supplemental_values=extra)


def build(batch):
    frozen = {r['entry_id']: r for r in read(batch, 'timeline')}
    points = read(batch, 'checkpoints')
    urls = {k: v['source_url'] for k, v in frozen.items()}
    if batch == 1:
        for m in ['jul', 'aug']:
            urls[m] = urls['hur26-02'].replace('may2026', m+'2026')
    elif batch == 2:
        for d in ('20260428', '20260526', '20260609', '20260623'):
            urls['azdm-'+d] = urls['azdm-20260407'].replace('20260407', d)
    else:
        for d in range(178, 245, 7):
            urls[f'masie-2026{d}'] = urls['masie-2026175'].replace('2026175', f'2026{d}')
    with ThreadPoolExecutor(4) as pool:
        for key, path in pool.map(fetch, urls.items()):
            row = extract(batch, key, path, frozen.get(key))
            eligible = []
            for p in points:
                limit = min(parse(p['crowd_observed_at_utc']), parse(p['as_of_utc']))
                if parse(row['eligible_after_utc']) < limit:
                    eligible.append(p['checkpoint_id'])
                if key in frozen:
                    visible = key in p['visible_entry_ids']
                    assert visible == (parse(row['source_time_proxy_utc']) < limit)
                    assert visible == (frozen[key]['text'] in p['input'])
            assert eligible or key == 'masie-2026245'
            yield dict(event_key=points[0]['event_key'], source_id=key, source_url=urls[key],
                       audited_existing=key in frozen, eligible_checkpoints=eligible, **row)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cache', type=Path)
    parser.add_argument('--offline', action='store_true')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    args.cache.mkdir(exist_ok=True, parents=True)
    rows = [r for b in (1, 2, 3) for r in build(b)]
    assert len(rows) == 43 and sum(r['audited_existing'] for r in rows) == 27
    content = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
    target = HERE / 'evidence.jsonl'
    if args.write:
        target.write_text(content)
    assert content == target.read_text()
    print('Verified 27 frozen entries and 16 additional primary releases.')
