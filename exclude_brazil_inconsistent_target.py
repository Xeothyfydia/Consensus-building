"""Reject a candidate-win headline paired with margin-bracket settlement text."""
import json
from verify_simple_forecasting_events import BASE,OUT,rows,fingerprint,digest,validate_exclusion,build
from curate_simple_event_verification import acquired

def exclude():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'Renan Santos win the first' in r['question'])
 condition=original['event_key'].split(':',1)[1];url='https://gamma-api.polymarket.com/markets?condition_ids='+condition+'&closed=true'
 proof=acquired(url,[condition,'margin of victory','higher range bracket'])
 record=dict(event_key=original['event_key'],status='excluded_inconsistent_question_and_rules',reviewed_at='2026-11-21',input_sha256=fingerprint(original),criteria_sha256=digest(original['resolution_criteria'].encode()),evidence_sources=[proof],explanation='The headline asks whether Renan Santos wins the first round, but the full frozen description defines a top-two margin-of-victory bracket, rounding to a higher bracket, with no unambiguous mapping to the candidate-win binary question. The exact native condition repeats the mismatch. A final No settlement does not repair an ambiguous training target. Preserve the original record and exclude it; do not silently rewrite the criteria.')
 validate_exclusion(record,original);path=OUT/'excluded_events_DO_NOT_PROMPT.json';records=json.loads(path.read_text()) if path.exists() else [];records=[r for r in records if r['event_key']!=record['event_key']]+[record];path.write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n');build()
 print('Excluded inconsistent target:',record['event_key'])
if __name__=='__main__':exclude()
