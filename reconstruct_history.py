"""Find pre-cutoff Wayback captures. Never promote index metadata to evidence.

Python stdlib only. Model packets remain empty until a person reviews archived
payloads and writes cited factual summaries; discovery never consumes labels.
"""
import concurrent.futures
import argparse
import datetime as dt
import hashlib
import http.client
import json
from pathlib import Path
import re
import time
import threading
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data/historical_reconstruction'
MAX_BYTES = 4 * 1024 * 1024
RATE_LOCK = threading.Lock()
LAST_REQUEST = 0.0


def stamp(value):
    return dt.datetime.fromisoformat(value).astimezone(dt.timezone.utc).strftime('%Y%m%d%H%M%S')


def eligible_capture(capture, cutoff):
    timestamp = capture.get('timestamp', '')
    return (capture.get('available') is True and str(capture.get('status')) == '200'
            and bool(re.fullmatch(r'\d{14}', timestamp)) and timestamp < stamp(cutoff))


def write(path, value):
    path = Path(path)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    temp.replace(path)


def canonical(url):
    parts = urllib.parse.urlsplit(url)
    query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    query = [(k,v) for k,v in query if not k.startswith('utm_') and k not in ('trk','itid')]
    return urllib.parse.urlunsplit((parts.scheme,parts.netloc,parts.path,
                                   urllib.parse.urlencode(query),''))


def build_inventory():
    events = json.loads((DATA/'events.json').read_text())
    discoveries = {x['event_id']:x for x in json.loads((DATA/'discovery.json').read_text())}
    # Read question fields only; do not read resolution or resolved_to into discovery.
    original = json.loads((ROOT/'data/retrospective-candidates/current_events_shortlist.json').read_text())
    questions = {x['question']['id']:x['question'] for x in original['questions']}
    extra = {
      '40695': ['https://www.federalreserve.gov/mediacenter/files/FOMCpresconf20260429.pdf',
                'https://www.pbs.org/video/power-of-the-fed-1777493645/',
                'https://ga.pbs-video.pbs.org/captions/newshour/8cbfd0ba-c18e-45b3-be1c-45652f17443c/captions/VLj1cA_caption_en.dfxp',
                'https://ga.pbs-video.pbs.org/captions/newshour/8cbfd0ba-c18e-45b3-be1c-45652f17443c/captions/ndgB4x_caption_en.srt',
                'https://ga.pbs-video.pbs.org/captions/newshour/8cbfd0ba-c18e-45b3-be1c-45652f17443c/captions/JmfCJL_caption_en.vtt'],
      '24819': ['https://www.csis.org/analysis/usmca-review-2026-six-scenarios-north-americas-future'],
    }
    candidates = []
    for event in events:
        eid = event['id']
        q = questions[eid]
        background = list(dict.fromkeys(re.findall(r'https?://[^\s<>\)\]"\\]+',q.get('background',''))))
        # Background links are leads, not historical evidence until independently archived.
        urls = [(u,'question_background_link') for u in background[:6]]
        urls += [(x['url'],'live_search_discovery') for x in discoveries.get(eid,{}).get('candidates',[])]
        urls += [(event['platform_url'],'human_forecast_page')]
        urls += [(u,'supplementary_lead') for u in extra.get(eid,[])]
        seen = set()
        for url, origin in urls:
            url = canonical(url)
            if url in seen:
                continue
            seen.add(url)
            candidates.append({'event_id':eid,'original_url':url,'discovery_origin':origin,
                               'forecast_cutoff_utc':event['forecast_cutoff_utc']})
    return candidates


def request(url, timeout=18, max_bytes=MAX_BYTES):
    global LAST_REQUEST
    with RATE_LOCK:
        pause = max(0, 1.0 - (time.monotonic() - LAST_REQUEST))
        time.sleep(pause)
        LAST_REQUEST = time.monotonic()
    req = urllib.request.Request(url,headers={'User-Agent':'ConsensusBuildingResearch/0.1'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = response.read(max_bytes + 1)
            return {'http_status':response.status,'final_url':response.url,
                    'content_type':response.headers.get('Content-Type',''),
                    'memento_datetime':response.headers.get('Memento-Datetime'),
                    'content_encoding':response.headers.get('Content-Encoding'),
                    'bytes':body,'over_size_limit':len(body)>max_bytes}
    except urllib.error.HTTPError as exc:
        try:
            excerpt = exc.read(512).lower()
        except (OSError,http.client.HTTPException):
            excerpt = b''
        return {'http_status':exc.code,'error':'HTTPError',
                'retry_after':exc.headers.get('Retry-After') if exc.headers else None,
                'error_response_server':exc.headers.get('Server') if exc.headers else None,
                'upstream_connection_failure':b'upstream connect error' in excerpt or b'remote connection failure' in excerpt}
    except Exception as exc:
        return {'http_status':None,'error':type(exc).__name__}


def lookup(candidate):
    record = dict(candidate, checked_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                  eligible_for_model=False, analyst_forecast_verified=False,
                  video_media_verified=False, transcript_verified=False, attempts=[])
    cutoff = candidate['forecast_cutoff_utc']
    target = dt.datetime.fromisoformat(cutoff) - dt.timedelta(seconds=1)
    captures = []
    # The API chooses nearest, not necessarily earlier. Try an older target only
    # if its nearest capture is too late. This is not an exhaustive CDX search.
    for offset in (0, 30):
        target_stamp = (target - dt.timedelta(days=offset)).strftime('%Y%m%d%H%M%S')
        api = 'https://archive.org/wayback/available?' + urllib.parse.urlencode(
                {'url':candidate['original_url'],'timestamp':target_stamp})
        response = request(api)
        attempt = {k:v for k,v in response.items() if k != 'bytes'}
        attempt.update(kind='wayback_available',request_url=api)
        body = response.get('bytes')
        if body:
            try:
                meta = json.loads(body)
                attempt['availability_response'] = meta
                closest = meta.get('archived_snapshots',{}).get('closest',{})
                if closest:
                    captures.append(closest)
                    if eligible_capture(closest,cutoff):
                        record['attempts'].append(attempt)
                        break
            except (ValueError,TypeError):
                attempt['parse_error'] = True
        record['attempts'].append(attempt)
        if not captures:
            break
        time.sleep(0.15)
    accepted = [c for c in captures if eligible_capture(c,cutoff)]
    if not accepted:
        if captures:
            record['status'] = 'excluded_no_pre_cutoff_capture_returned'
        elif any(a.get('http_status') == 200 and not a.get('parse_error') for a in record['attempts']):
            record['status'] = 'no_capture_returned_not_proof_of_absence'
        else:
            record['status'] = 'archive_index_unavailable'
        return record
    capture = max(accepted,key=lambda c:c['timestamp'])
    record['capture_timestamp'] = capture['timestamp']
    record['archive_url'] = capture['url'].replace('http://web.archive.org/','https://web.archive.org/')
    # Raw archived payload; do not run JS, load images, or follow page resources.
    payload_url = 'https://web.archive.org/web/' + capture['timestamp'] + 'id_/' + candidate['original_url']
    payload = request(payload_url)
    attempt = {k:v for k,v in payload.items() if k != 'bytes'}
    attempt.update(kind='archive_payload',request_url=payload_url)
    record['attempts'].append(attempt)
    replay_mode = 'identity'
    # Some gateways fail identity replay while the same dated standard replay
    # succeeds. This is one bounded alternate representation, never a live URL.
    # Do not retry rate limits or access denials through this fallback.
    if payload.get('http_status') in (None,500,502,503,504):
        payload_url = 'https://web.archive.org/web/' + capture['timestamp'] + '/' + candidate['original_url']
        payload = request(payload_url)
        attempt = {k:v for k,v in payload.items() if k != 'bytes'}
        attempt.update(kind='archive_payload_standard_fallback',request_url=payload_url)
        record['attempts'].append(attempt)
        replay_mode = 'standard_with_archive_wrapper'
    if payload.get('http_status') != 200:
        record['status'] = 'pre_cutoff_indexed_payload_unavailable'
        return record
    final = urllib.parse.urlsplit(payload['final_url'])
    match = re.search(r'/web/(\d{14})',final.path)
    if final.hostname != 'web.archive.org' or not match or match.group(1) >= stamp(cutoff):
        record['status'] = 'excluded_live_or_post_cutoff_redirect'
        return record
    if payload.get('memento_datetime'):
        import email.utils
        try:
            memento = email.utils.parsedate_to_datetime(payload['memento_datetime'])
        except (ValueError,TypeError):
            record['status'] = 'excluded_invalid_memento_header'
            return record
        if memento >= dt.datetime.fromisoformat(cutoff):
            record['status'] = 'excluded_post_cutoff_memento_header'
            return record
        if replay_mode == 'standard_with_archive_wrapper' and stamp(memento.isoformat()) != match.group(1):
            record['status'] = 'excluded_standard_replay_memento_mismatch'
            return record
    elif replay_mode == 'standard_with_archive_wrapper':
        record['status'] = 'excluded_standard_replay_missing_memento_header'
        return record
    if payload['over_size_limit']:
        record['status'] = 'payload_exceeds_size_limit'
        return record
    data = payload['bytes']
    text = data[:20000].decode('utf-8','replace').lower()
    if ('text/html' in payload['content_type'] and
        any(x in text for x in ['wayback machine has not archived that url',
                               'this url has been excluded', 'robot check', 'verify you are human',
                               'please wait for verification'])):
        record['status'] = 'archive_error_or_challenge_page'
        return record
    record.update(status='archived_payload_retrieved_pending_review',
                  payload_sha256=hashlib.sha256(data).hexdigest(),payload_bytes=len(data),
                  content_type=payload['content_type'],payload_capture_timestamp=match.group(1),
                  content_encoding=payload.get('content_encoding'),payload_replay_mode=replay_mode,
                  article_body_review_required=True)
    # Keep intermediate raw payloads outside the model corpus and out of git.
    scratch = ROOT/'work/historical_archive_payloads'
    scratch.mkdir(parents=True,exist_ok=True)
    key = hashlib.sha256((candidate['event_id']+candidate['original_url']).encode()).hexdigest()[:20] + '-' + record['payload_sha256'][:16]
    (scratch/(key+'.bin')).write_bytes(data)
    record['review_payload_file'] = 'work/historical_archive_payloads/'+key+'.bin'
    return record


def report(records):
    events = json.loads((DATA/'events.json').read_text())
    review_path = DATA/'reviews.json'
    reviews = json.loads(review_path.read_text()) if review_path.exists() else []
    evidence_by_event = {e['id']:[] for e in events}
    for review in reviews:
        source = next(r for r in records if r['event_id']==review['event_id']
                      and r['original_url']==review['original_url'])
        if review['payload_sha256'] != source.get('payload_sha256'):
            raise ValueError('Reviewed payload no longer matches archived source')
        capture = source.get('payload_capture_timestamp',source.get('capture_timestamp',''))
        if not re.fullmatch(r'\d{14}',capture) or capture >= stamp(source['forecast_cutoff_utc']):
            raise ValueError('Review refers to a post-cutoff or invalid capture')
        if review['review_status'] == 'approved_historical_summary':
            evidence_by_event[review['event_id']].append(review)
    rows = []
    for event in events:
        group = [r for r in records if r['event_id']==event['id']]
        indexed = [r for r in group if r.get('capture_timestamp')]
        readable = [r for r in group if r['status']=='archived_payload_retrieved_pending_review']
        rows.append(dict(event,candidate_sources=len(group),pre_cutoff_indexed=len(indexed),
                         archived_payloads_retrieved=len(readable),
                         reviewed_model_safe_sources=len(evidence_by_event[event['id']]),
                         status='NOT_READY',archive_links=[r['archive_url'] for r in indexed]))
    write(DATA/'coverage.json',rows)
    # No labels, live articles, search snippets, or unverified archive content.
    write(DATA/'model_packets.json',{'ready':False,'events':[
        {'id':e['id'],'forecast_cutoff_utc':e['forecast_cutoff_utc'],
         'evidence':evidence_by_event[e['id']],
         'ready':False,'reason':'Partial historical notes only; contemporaneous news and independent analyst-forecast coverage remains incomplete.'}
        for e in events]})
    lines=['# Historical reconstruction coverage','',
           'All events remain NOT READY until archived content is retrieved and reviewed. '
           'A pre-cutoff index entry alone is not verified historical evidence.','',
           '| Event ID | Forecast cutoff (UTC) | Candidate URLs | Pre-cutoff indexed | Payloads retrieved | Reviewed model-safe |',
           '|---|---|---:|---:|---:|---:|']
    for r in rows:
        lines.append(f"| {r['id']} | {r['forecast_cutoff_utc'][:10]} 00:00 | {r['candidate_sources']} | {r['pre_cutoff_indexed']} | {r['archived_payloads_retrieved']} | {r['reviewed_model_safe_sources']} |")
    (DATA/'COVERAGE.md').write_text('\n'.join(lines)+'\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--retry-unavailable-per-event',type=int,default=0)
    args = parser.parse_args()
    candidates = build_inventory()
    write(DATA/'source_candidates.json',candidates)
    checkpoint = DATA/'archive_records.json'
    old = json.loads(checkpoint.read_text()) if checkpoint.exists() else []
    indexed = {(r['event_id'],r['original_url']):r for r in old}
    pending = [c for c in candidates if (c['event_id'],c['original_url']) not in indexed]
    if args.retry_unavailable_per_event:
        counts = {}
        for candidate in candidates:
            key = (candidate['event_id'],candidate['original_url'])
            previous = indexed.get(key,{})
            if previous.get('status') != 'archive_index_unavailable':
                continue
            event = candidate['event_id']
            if counts.get(event,0) >= args.retry_unavailable_per_event:
                continue
            # Skip obviously post-cutoff URL dates in this retry prioritization.
            dates = re.findall(r'(202[0-9])[-/](\d{2})[-/](\d{2})',candidate['original_url'])
            if any('-'.join(parts) >= candidate['forecast_cutoff_utc'][:10] for parts in dates):
                continue
            counts[event] = counts.get(event,0)+1
            pending.append(candidate)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for record in pool.map(lookup,pending):
            key = (record['event_id'],record['original_url'])
            if key in indexed:
                previous = indexed[key]
                record['previous_status'] = previous['status']
                record['attempts'] = previous.get('attempts',[]) + record['attempts']
            indexed[key] = record
            write(checkpoint,list(indexed.values()))
            print(record['event_id'],record['status'],flush=True)
    records = list(indexed.values())
    report(records)
    print('Checked',len(records),'candidate URLs across',len(set(r['event_id'] for r in records)),'events')


if __name__=='__main__':
    main()
