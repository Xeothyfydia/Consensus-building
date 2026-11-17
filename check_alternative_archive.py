"""Check Arquivo.pt version-history metadata for uncovered historical events."""
import json
import urllib.parse

import reconstruct_history as history


def main():
    records=json.loads((history.DATA/'archive_records.json').read_text())
    events=json.loads((history.DATA/'events.json').read_text())
    candidates=json.loads((history.DATA/'source_candidates.json').read_text())
    result=[]
    for event in events:
        if any(r['event_id']==event['id'] and r.get('payload_sha256') for r in records):
            continue
        group=[c for c in candidates if c['event_id']==event['id']
               and 'wikipedia.org' not in c['original_url']
               and c['discovery_origin']!='human_forecast_page']
        candidate=group[0]
        api='https://arquivo.pt/textsearch?'+urllib.parse.urlencode(
                {'versionHistory':candidate['original_url'],'maxItems':50})
        response=history.request(api)
        row={'event_id':event['id'],'original_url':candidate['original_url'],
             'api_url':api,'forecast_cutoff_utc':event['forecast_cutoff_utc'],
             'http_status':response.get('http_status'),'eligible_for_model':False,
             'status':'index_unavailable','pre_cutoff_versions':[]}
        if response.get('http_status')==200:
            try:
                data=json.loads(response['bytes'])
                for item in data.get('response_items',[]):
                    timestamp=str(item.get('tstamp',''))
                    if len(timestamp)==14 and timestamp.isdigit() and timestamp<history.stamp(event['forecast_cutoff_utc']):
                        row['pre_cutoff_versions'].append({k:item.get(k) for k in
                               ['tstamp','originalURL','linkToArchive','mimeType','statusCode']})
                row['status']=('pre_cutoff_indexed_pending_payload_review' if row['pre_cutoff_versions']
                               else 'no_pre_cutoff_version_returned_not_proof_of_absence')
            except (ValueError,TypeError):
                row['status']='invalid_index_response'
        result.append(row)
        history.write(history.DATA/'alternative_archive_records.json',result)
        print(event['id'],row['status'],flush=True)


if __name__=='__main__':
    main()
