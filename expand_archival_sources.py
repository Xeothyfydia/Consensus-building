"""Bounded archive expansion for the eight-event workset; no model admission."""
import concurrent.futures
import json
import re

import reconstruct_history as h


def main():
    data=h.ROOT/'data/acquisition'
    events={e['id']:e for e in json.loads((data/'workset.json').read_text())['events']}
    old=json.loads((h.DATA/'archive_records.json').read_text())
    known={(r['event_id'],r['original_url']):r for r in old}
    questions=json.loads((h.ROOT/'data/retrospective-candidates/current_events_shortlist.json').read_text())['questions']
    leads=[]
    for row in questions:
        q=row['question']
        if q['id'] not in events:
            continue
        for url in dict.fromkeys(re.findall(r'https?://[^\s<>\)\]"\\]+',q.get('background',''))):
            leads.append({'event_id':q['id'],'original_url':h.canonical(url),'discovery_origin':'full_question_background_link_expansion'})
    for row in json.loads((data/'specialist_discovery.json').read_text()):
        for lead in row['candidates']:
            leads.append({'event_id':row['event_id'],'original_url':h.canonical(lead['url']),
                          'discovery_origin':'named_specialist_or_original_publication_search'})
    path=data/'archival_records.json'
    result=json.loads(path.read_text()) if path.exists() else []
    keys={(r['event_id'],r['original_url']) for r in result}
    todo=[]
    for lead in leads:
        key=(lead['event_id'],lead['original_url'])
        if key in keys:
            continue
        keys.add(key)
        lead['forecast_cutoff_utc']=events[lead['event_id']]['forecast_cutoff_utc']
        if key in known:
            prior=known[key]
            result.append(dict(lead,status='reused_previous_archive_check',
                               previous_status=prior['status'],capture_timestamp=prior.get('capture_timestamp'),
                               payload_sha256=prior.get('payload_sha256'),archive_url=prior.get('archive_url'),
                               eligible_for_model=False))
        else:
            todo.append(lead)
    h.write(path,result)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for record in pool.map(h.lookup,todo):
            result.append(record)
            h.write(path,result)
            print(record['event_id'],record['status'],flush=True)
    print('Archive expansion records',len(result),'new checks',len(todo))


if __name__=='__main__':
    main()
