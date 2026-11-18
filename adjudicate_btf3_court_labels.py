"""Curator-authored exact-target adjudications verified against official judicial bytes.
Only writes outcome/audit registries. Does not create model evidence.
"""
import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
def clean(s):return ' '.join(re.sub(r'(?<=\w)-\s+(?=\w)','',s).split()).casefold()
# These are substantive review judgments, not keyword-derived labels.
REVIEWS={
'24-856':(0,['Barrett, J., delivered the opinion','dissenting in part','Sotomayor'], 'The official vote line includes partial and full dissents; judgment is not 9–0.'),
'24-872':(0,['The writ of certiorari is dismissed as improvidently granted'],'The criteria explicitly resolve a DIG as No; the operative order is a DIG.'),
'24-7351':(1,['reversed and remanded','Kavanaugh, J., delivered the opinion'],'The Court reverses the judgment adverse to Pitchford and remands, satisfying the petitioner-favoring disposition criterion.'),
'25-1083':(1,['The TPS statute bars judicial review of non-constitutional claims','1254a(b)(5)(A)'],'The Court holds the statutory bar applies to nonconstitutional claims, including the APA claims at issue. It does not bar all constitutional review.'),
'24-1260':(0,['The federal election-day statutes do not prevent Mississippi','nothing in the federal election-day statutes'],'The holding rejects an election-day receipt requirement; the question asks for the opposite holding.'),
'24-1046':(1,['violates the Second and Fourteenth Amendments','reversed and remanded'],'The holding invalidates the challenged Hawaii rule and reverses/remands the Ninth Circuit judgment, favoring the petitioners.'),
'24-820':(1,['24–860','exceed[s its] statutory authority','the Commission\'s policy statement is invalid'],'The consolidated majority includes Carter and applies the statutory-authority limit to invalidate the Commission provision. This satisfies the specified substantive holding, independent of who won the judgment.')}
def main():
 docs=json.loads((OUT/'primary_outcome_documents_DO_NOT_PROMPT.json').read_text());events={e['event_key']:e for e in map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines())};labels={e['event_key']:e['resolution'] for e in map(json.loads,(OUT/'outcomes_DO_NOT_PROMPT.jsonl').read_text().splitlines())};reviews=[];status=[]
 for doc in docs:
  if doc['docket'] not in REVIEWS:continue
  value,locators,reason=REVIEWS[doc['docket']];b=(ROOT/doc['payload_file']).read_bytes();text=clean((ROOT/doc['reading_file']).read_text())
  if hashlib.sha256(b).hexdigest()!=doc['payload_sha256'] or not all(clean(x) in text for x in locators):raise ValueError('Adjudication supporting document/locator mismatch: '+doc['docket'])
  e=events[doc['event_key']]
  r=dict(event_key=doc['event_key'],docket=doc['docket'],source_url=doc['url'],payload_sha256=doc['payload_sha256'],criteria_sha256=hashlib.sha256(e['resolution_criteria'].encode()).hexdigest(),adjudicated_label=value,provider_label=labels[doc['event_key']],agrees_with_provider=value==labels[doc['event_key']],decision_date=doc['decision_date'],reason=reason,support_locators=locators,adjudication_status='source_verified_by_curator',reviewer='AI-assisted source adjudication; no independent human certification claimed',forecast_input_forbidden=True)
  reviews.append(r);status.append({k:r[k] for k in ['event_key','criteria_sha256','adjudication_status']})
 (OUT/'court_label_adjudications_DO_NOT_PROMPT.json').write_text(json.dumps(reviews,indent=2,ensure_ascii=False)+'\n')
  # Preserve independently reviewed non-court events on a reproducible rerun.
 status_path=OUT/'label_adjudication_status.json';previous=json.loads(status_path.read_text()) if status_path.exists() else [];merged={r['event_key']:r for r in previous}
 for r in status:merged[r['event_key']]=r
 status_path.write_text(json.dumps(list(merged.values()),indent=2)+'\n');print('source-verified court labels',len(reviews),'provider matches',sum(r['agrees_with_provider'] for r in reviews))
if __name__=='__main__':main()
