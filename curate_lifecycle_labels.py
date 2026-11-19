"""Outcome-only adjudication. These documents never become forecast source notes."""
import hashlib,json
from pathlib import Path
from extract_lifecycle_reading_aids import decode_html
from extract_training_review_text import Text
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3'
def validate_label(r):
 body=(ROOT/r['payload_file']).read_bytes()
 if hashlib.sha256(body).hexdigest()!=r['payload_sha256']:raise ValueError('Outcome byte hash mismatch')
 text=' '.join((ROOT/r['reading_file']).read_text().split())
 if not all(x in text for x in r['support_locators']):raise ValueError('Outcome support missing')
 if not r['forecast_input_forbidden']:raise ValueError('Outcome cannot enter inputs')
 events=[json.loads(s) for s in (OUT/'active_questions_REVIEW_ONLY.jsonl').read_text().splitlines()]
 event=next(e for e in events if e['event_key']==r['event_key'])
 if hashlib.sha256(event['resolution_criteria'].encode()).hexdigest()!=r['criteria_sha256']:raise ValueError('Outcome criteria mismatch')
def main():
 acquired=json.loads((OUT/'outcome_followup_acquisition_DO_NOT_PROMPT.json').read_text());source=next(r for r in acquired if 'AC0469b.htm' in r['source_url'] and r.get('payload_file'))
 parser=Text();parser.feed(decode_html((ROOT/source['payload_file']).read_bytes()));(ROOT/source['reading_file']).write_text('\n'.join(parser.parts))
 events=[json.loads(s) for s in (OUT/'active_questions_REVIEW_ONLY.jsonl').read_text().splitlines()];event=next(e for e in events if e['event_key'].startswith('btf3:8a03f5c1'))
 label=next(json.loads(s) for s in (ROOT/'training_data/btf3/outcomes_DO_NOT_PROMPT.jsonl').read_text().splitlines() if json.loads(s)['event_key']==event['event_key'])
 if float(label['resolution'])!=0:raise ValueError('Provider disagreement requires separate dispute review')
 r={k:source[k] for k in ['source_url','payload_sha256','payload_file','reading_file']}
 r.update(event_key=event['event_key'],criteria_sha256=hashlib.sha256(event['resolution_criteria'].encode()).hexdigest(),adjudicated_label=0,provider_label=0.0,agrees_with_provider=True,reason='The official June 26 dossier identifies the text approved for reporting on June 24 and explicitly states that voters cannot express preferences for candidates within its lists. Explanatory references to existing overseas preference voting describe background law, not a newly introduced preference mechanism in the domestic list system.',support_locators=['26/06/2026','24 giugno','conferito il mandato ai relatori','Non è prevista la possibilità','voto di preferenza','candidati interni alle liste'],decision_date='2026-06-24',adjudication_status='source_verified_by_curator',reviewer='AI-assisted source adjudication; no independent human certification claimed',forecast_input_forbidden=True,source_availability_basis='June 26 official dossier preserved in October 11 archive; admissible as outcome evidence only, never as pre-decision forecast evidence.',limits='No exact first-public hour established. Existing overseas voting provisions are distinct from the new domestic-list mechanism; preserve the original question wording.')
 validate_label(r)
 from curate_readiness_label_additions import additions
 labels=[r]+additions(events,validate_label)
 (OUT/'label_adjudications_DO_NOT_PROMPT.json').write_text(json.dumps(labels,indent=2,ensure_ascii=False)+'\n');print('Lifecycle source-adjudicated outcomes:',len(labels))
if __name__=='__main__':main()
