"""Isolated label corroboration. Never writes forecast packets or teacher targets."""
import hashlib,json
from pathlib import Path
from assemble_btf3_opinions import norm
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
def main():
 q=json.loads((OUT/'reading_queue.json').read_text());labels={x['event_key']:x['resolution'] for x in map(json.loads,(OUT/'outcomes_DO_NOT_PROMPT.jsonl').read_text().splitlines())};checks=[]
 specs=[('lirr-strike-fallout',1,['The first trains to hit the rails since May 16','at noon on Tuesday'],'A May 19 restart after no trains since May 16 entails a full calendar day without scheduled trains.','Credible local transport reporting; primary service-log corroboration remains desirable.'),('24-872_ec8f.pdf',0,['May 21, 2026','The writ of certiorari is dismissed as improvidently'],'The official DIG disposition explicitly resolves No under the question criteria.','Primary judicial disposition checked; independent second adjudicator still absent.'),('supreme-court-reserves-judgement-on-review',1,['14 May 2026','nine-judge bench','reserved its verdict'],'The dated report corroborates reservation of judgment, the target rather than delivery of a final verdict.','Add a designated legal outlet or official court record before final label adjudication.')]
 for fragment,expected,locators,reason,limit in specs:
  r=next(r for r in q if fragment in r['original_url']);text=norm((ROOT/r['reading_file']).read_text());ok=hashlib.sha256((ROOT/r['payload_file']).read_bytes()).hexdigest()==r['payload_sha256'] and all(norm(x) in text for x in locators)
  if not ok:raise ValueError('Corroborating source version or locator mismatch')
  checks.append(dict(event_key=r['event_key'],provider_label=labels[r['event_key']],source_supported_label=expected,agrees_with_provider=labels[r['event_key']]==expected,url=r['original_url'],payload_sha256=r['payload_sha256'],reason=reason,limits=limit,reviewer_kind='AI-assisted independent-source corroboration; not an independent human adjudication',final_adjudication_complete=False,forecast_input_forbidden=True))
 (OUT/'outcome_corroboration_DO_NOT_PROMPT.json').write_text(json.dumps(checks,indent=2)+'\n');print('Isolated corroborations',len(checks),'matching provider',sum(x['agrees_with_provider'] for x in checks))
if __name__=='__main__':main()
