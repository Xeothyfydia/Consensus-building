"""Preserve an open-ended creator-settled question without training on its No."""
import json
from verify_simple_forecasting_events import BASE,OUT,rows,fingerprint,digest,validate_exclusion,build
from verify_manifold_events import exact_manifold

def exclude():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='manifold:dUzApqSQdN')
 proof,m=exact_manifold(original)
 record=dict(event_key=original['event_key'],status='excluded_undefined_resolution_horizon',reviewed_at='2026-11-21',input_sha256=fingerprint(original),criteria_sha256=digest(original['resolution_criteria'].encode()),evidence_sources=[proof],explanation='The frozen and native descriptions require substantive Hamas disarmament and voluntary relinquishment of control, including succession exceptions, but give no definite event deadline. Waiting 1–2 weeks after an announcement is an assessment lag, not an end horizon. The creator resolved No in July 2026, but a trading close or creator resolution timestamp is not substituted for an explicit event deadline. Exclude this ambiguous finite-time negative target; preserve its original label and wording, and do not invent a 2026 cutoff.')
 validate_exclusion(record,original);path=OUT/'excluded_events_DO_NOT_PROMPT.json';rs=json.loads(path.read_text());rs=[r for r in rs if r['event_key']!=record['event_key']]+[record];path.write_text(json.dumps(rs,indent=2,ensure_ascii=False)+'\n');build()
 print('Excluded undefined resolution horizon:',record['event_key'])

if __name__=='__main__':exclude()
