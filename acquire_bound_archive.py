"""Acquire a historical replay bound to its CDX identity and payload digest."""
import json
from urllib.parse import urlencode
from verify_diverse_elections import cached_fetch
from curate_simple_event_verification import acquired
from verify_simple_forecasting_events import ROOT,check_source

def latest_archive(url,before_day):
 cdx='https://web.archive.org/cdx/search/cdx?'+urlencode(dict(url=url,output='json',filter='statuscode:200',to=before_day,limit=-1))
 meta=cached_fetch(cdx,'historical_archive_discovery')
 if not meta.get('payload_file'):raise ValueError('Historical archive index unavailable')
 doc=json.loads((ROOT/meta['payload_file']).read_bytes())
 if len(doc)!=2:raise ValueError('No unique last historical capture')
 row=dict(zip(doc[0],doc[1]));stamp=row['timestamp'];original=row['original']
 replay=f'https://web.archive.org/web/{stamp}id_/{original}'
 record=cached_fetch(replay,'archived_pre_forecast_background')
 if not record.get('payload_file'):raise ValueError('Historical replay unavailable')
 proof=acquired(replay,[])
 proof.update(source_url=original,archive_url=replay,replay_final_url=record['final_url'],availability_kind='cdx_bound_capture',capture_timestamp=stamp,cdx_payload_file=meta['payload_file'],cdx_payload_sha256=meta['payload_sha256'])
 return proof
