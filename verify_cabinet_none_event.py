"""Cabinet question paused after a pre-forecast temporal-conflict finding."""
import json
from verify_simple_forecasting_events import OUT,check_source

def verify():
 record=next(r for r in json.loads((OUT/'blocked_events_DO_NOT_PROMPT.json').read_text()) if r['event_key']=='polymarket:0x50f740162f52bcef8c8035e5b175c7ad6f5230b7ffbed4cbd5733ff93fc91168')
 for source in record['evidence_sources']:check_source(source)
 raise ValueError('Known pre-forecast departure/window conflict. Reconcile the blocked evidence before attempting admission; the withdrawn review is audit material only.')

if __name__=='__main__':verify()
