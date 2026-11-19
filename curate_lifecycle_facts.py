"""Curator-selected paraphrases; validate exact archived bytes and text locators."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3'
SPECS=[
('cb02fc66','spravy.stvr.sk','Koalícia odsunula zrušenie voľby poštou zo zahraničia na jeseň','STVR/TASR reported that parliament voted on June 17 to postpone debate on the postal-voting proposal to the next regular session, scheduled for September 15.','A postponement report is not proof that no qualifying law could pass before the question deadline.'),
('875db6ec','consilium.europa.eu','Member states’ representatives approved today the Council’s position','The Council announced its negotiating position on the defence Omnibus V simplification package on November 26, 2025.','A Council position is not European Parliament plenary approval.'),
('9cad0ef3','ppl24-661.html',"déposé à l'Assemblée Nationale le 11 mars 2025",'The archived Senate dossier records the assisted-dying proposal being filed in the National Assembly on March 11, 2025, and reaching a second Senate reading in February 2026.','This May 11 capture cannot establish votes or legal developments after that capture.'),
('c7840c6b','ppl25-304.html','Procédure accélérée engagée par le Gouvernement le 23 janvier 2026','The Senate dossier records accelerated procedure for the minors/social-media proposal from January 23, 2026, and a second National Assembly reading beginning April 1.','Procedural progression does not establish promulgation or the final scope of a ban.'),
('c28c7171','bills/4080/stages','12 February 2026','The archived Representation of the People Bill stages page records first reading on February 12, second reading on March 2, and reintroduction on May 14. Report stage still has no announced date in this capture.','Future stage dates on the page are explicitly provisional; no eventual passage is inferred.'),
]
def validate(r):
 from build_lifecycle_dataset import capture,time
 if r.get('publication_date_claim') and time(r['publication_date_claim'])>capture(r):raise ValueError('Publication claim is after archived capture')
 body=(ROOT/r['payload_file']).read_bytes()
 if hashlib.sha256(body).hexdigest()!=r['payload_sha256']:raise ValueError('Payload hash mismatch')
 restrictions=OUT/'source_review_decisions_DO_NOT_PROMPT.json'
 if restrictions.exists() and any(x['event_key']==r['event_key'] and x['payload_sha256']==r['payload_sha256'] for x in json.loads(restrictions.read_text())):raise ValueError('Source excluded from forecast evidence')
 text=(ROOT/r['reading_file']).read_text()
 if not all(c in text for c in r['supporting_text_locators']):raise ValueError('Text locator missing')
 expected='https://web.archive.org/web/'+r['capture_timestamp']+'/'+r['url']
 if r['archive_url']!=expected:raise ValueError('Archive locator mismatch')
 queue=json.loads((OUT/'reading_queue_DO_NOT_PROMPT.json').read_text())
 fields=['event_key','url','capture_timestamp','payload_sha256','payload_file','reading_file']
 if not any(all(q[k]==r[k] for k in fields) for q in queue):raise ValueError('Source not bound to retrieved archive record')
def main():
 queue=json.loads((OUT/'reading_queue_DO_NOT_PROMPT.json').read_text());notes=[]
 for prefix,url,locator,summary,limits in SPECS:
  matches=[r for r in queue if r['event_key'].startswith('btf3:'+prefix) and url in r['url'] and locator in (ROOT/r['reading_file']).read_text()]
  if not matches:raise ValueError('Reviewed source unavailable: '+prefix)
  r=min(matches,key=lambda r:r['capture_timestamp']);note={k:r[k] for k in ['event_key','url','capture_timestamp','payload_sha256','payload_file','reading_file']}
  note.update(source_id='lifecycle-reviewed-'+prefix,archive_url='https://web.archive.org/web/'+r['capture_timestamp']+'/'+r['url'],summary=summary,limits=limits,supporting_text_locators=[locator],publication_date_claim=None,dating_basis='Availability established by this archived capture; earlier dates mentioned in the summary describe events, not proof of earlier source availability.',review_status='curator_reviewed_factual_paraphrase')
  validate(note);notes.append(note)
 from lifecycle_additional_reviews import reviewed_additions
 facts,opinions=reviewed_additions(queue,validate,ROOT);notes+=facts
 (OUT/'reviewed_opinion_specs.json').write_text(json.dumps(opinions,indent=2,ensure_ascii=False)+'\n')
 (OUT/'reviewed_fact_specs.json').write_text(json.dumps(notes,indent=2,ensure_ascii=False)+'\n');print('Validated factual additions:',len(notes))
if __name__=='__main__':main()
