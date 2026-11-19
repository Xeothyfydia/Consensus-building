"""Record rejected shortcuts and source exclusions without promoting outcomes or text."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3'
def main():
 queue=json.loads((OUT/'reading_queue_DO_NOT_PROMPT.json').read_text());excluded=[]
 for prefix,url,reason,role in [
 ('94ab0498','2022-investment-climate','A 2022 macroeconomic overview does not substantiate this specific CCJ vote or contemporaneous event coverage.','irrelevant_for_event_coverage'),
 ('f8f96842','chosun.com','The captured reading aid contains only a headline, without substantive reporting to verify the constitutional-vote question.','insufficient_body'),
 ('8a03f5c1','ansa.it','Captured June 30, after the June 24 committee decision. It can corroborate the outcome in isolation, but cannot support a pre-decision forecast.','terminal_only_not_forecast')]:
  for r in queue:
   if r['event_key'].startswith('btf3:'+prefix) and url in r['url']:
    excluded.append(dict(event_key=r['event_key'],url=r['url'],payload_sha256=r['payload_sha256'],capture_timestamp=r['capture_timestamp'],decision=role,reason=reason,previously_admitted_to_lifecycle_forecast_inputs=False,forecast_input_forbidden=True))
 (OUT/'source_review_decisions_DO_NOT_PROMPT.json').write_text(json.dumps(excluded,indent=2)+'\n')
 pending=[
 dict(prefix='82ee0f1f',decision='label_not_adjudicated',reason='June 26 OFAC additions list addresses in India, Panama and Sudan. This particular notice does not show a new UAE-based designation, but cannot establish absence across the entire forecast window.'),
 dict(prefix='85f752b6',decision='label_not_adjudicated',reason='A March preliminary rule and a May announcement of a June hearing do not establish a final merits verdict or the absence of one by July 1. Related writs need case-level identification.'),
 dict(prefix='966d0840',decision='label_not_adjudicated',reason='A presidential primary taking place does not exclude an injunction affecting another ADC primary or another point in the target window.'),
 dict(prefix='e7e32104',decision='label_not_adjudicated',reason='A June candidate overview does not establish the complete announcement history of all four incumbents through July 1.'),
 dict(prefix='92c5747b',decision='conversion_order_not_resolution_of_court_question',reason='The June executive order implementing the policy is distinct from the target court injunction. It must not shorten this question’s forecast window.')]
 for r in pending:r['forecast_input_forbidden']=True
 (OUT/'pending_label_review_decisions_DO_NOT_PROMPT.json').write_text(json.dumps(pending,indent=2)+'\n');print('Source exclusions/role restrictions:',len(excluded),'pending-label reviews:',len(pending))
if __name__=='__main__':main()
