"""Quarantine unsafe/uncertain retrospective checkpoints before generation.
Timing evidence is post-outcome audit material and NEVER enters forecast prompts.
Negative deadlines are screened against the original criteria, not represented as
independent verification of the benchmark's outcome label.
"""
import concurrent.futures
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request
from extract_training_review_text import Text
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data';V2=DATA/'v2'
# Conservative UTC day starts discard the entire outcome/signal day.
# None quarantines the entire event until the indicated ambiguity is resolved.
POSITIVE={
'24819':('2026-07-01','review_conclusion_supported','https://ustr.gov/about/policy-offices/press-office/press-releases/2026/july/ambassador-greer-issues-statement-usmca-joint-review','USTR reports the July 1 joint review did not renew the agreement. Earlier negotiating pessimism is not the completed review.'),
'42088':('2026-06-30','decision_date_supported','https://www.supremecourt.gov/opinions/25pdf/24-621_h315.pdf','Official opinion identifies June 30 as decision day. Final merits decision, not oral argument, is the qualifying event.'),
'43167':('2026-06-04','conservative_provider_bound','https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00163.htm','Official passage vote is June 5 at 04:42; provider records June 4. Retain the earlier June 4 exclusion bound; never substitute the failed motion-to-commit vote for passage.'),
'43283':(None,'quarantined_target_measurement','https://waymo.com/blog/shorts/growing-to-1400-sqm/','May 13 announces future expansion, not the RoboTracker threshold-crossing timestamp specified by the question. No safe exact measurement boundary established.'),
'40701':(None,'quarantined_target_and_date','https://www.billboard.com/charts/hot-100/','Need the first actual Hot 100 entry publication date and evidence that the song was primarily AI-generated; genre-chart hits and detector allegations are insufficient.'),
'40730':('2026-06-22','conservative_resignation_signal','https://commonslibrary.parliament.uk/research-briefings/sn03938/','Parliament records Starmer announcing resignation June 22. Use that earliest strong signal, while formal opening versus July nominations still requires rule-level adjudication.'),
'40967':('2026-06-22','conservative_resignation_signal','https://www.gov.uk/government/ministers/prime-minister','Official government page places successor appointment on July 20. Exclude from the earlier June 22 announced-resignation signal rather than allowing near-certain later episodes.'),
'43494':('2026-07-14','conservative_policy_signal','https://gov.texas.gov/news/post/governor-abbott-directs-comprehensive-data-center-audit','Texas announced a binding connection audit August 3, before provider resolution August 10. July 14 New York restrictions may be an earlier qualifying signal; exclude from July 14 pending grid-versus-construction and non-reversal adjudication.'),
'44358':('2026-07-20','conservative_deployment_signal','https://www.reuters.com/world/middle-east/lebanese-army-deploys-southern-town-after-israeli-withdrawal-official-says-2026-07-21/','July 20 announcements and July 21 reported deployment precede July 28 provider resolution. The question requires both specified zones and seven days: do not equate announcement with completion. Exclude from the earlier signal.'),
'44913':(None,'quarantined_provider_date_conflict','https://www.toronto.ca/city-government/elections/voter-information/','Official election day is October 26, but provider resolution date is October 25. Audit the label and timestamp interpretation before admitting episodes.'),
'CONTROLS-2026-D':(None,'quarantined_market_adjudication','https://www.congress.gov/','Market permits early resolution by consensus media calls, alternatively party control in February 2027. Need actual call-time and exact market-rule adjudication, not a generic results date.')}
NEGATIVE_DEADLINES={'37523':'2026-06-01','38940':'2026-07-01','40695':'2026-05-15','41206':'2026-07-01','43452':'2026-10-01','43841':'2026-09-01','43881':'2026-09-01','43911':'2026-08-01','44230':'2026-09-01','43709':'2026-09-01','44919':'2026-09-01','43304':'2026-11-01','40238':'2026-11-03'}

def read_rows(name):return [json.loads(s) for s in (DATA/name).read_text().splitlines()]
def primary(url):
    row={'url':url,'role':'timing_audit_only_do_not_prompt'}
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Consensus-building timing audit'}),timeout=25) as f:body=f.read(6*1024*1024);row['http_status']=f.status
        digest=hashlib.sha256(body).hexdigest();folder=ROOT/'work/training/timing_payloads';folder.mkdir(exist_ok=True)
        raw=folder/(digest+'.bin');raw.write_bytes(body)
        if body.startswith(b'%PDF'):
            textpath=folder/(digest+'.txt');subprocess.run(['pdftotext',str(raw),str(textpath)],check=True,capture_output=True);text=textpath.read_text()
        else:
            parser=Text();parser.feed(body.decode(errors='replace'));text=' '.join(parser.parts)
        row.update(payload_sha256=digest,text_sha256=hashlib.sha256(text.encode()).hexdigest(),local_review_text=str((folder/(digest+'.txt')).relative_to(ROOT)),review_required=True)
        (folder/(digest+'.txt')).write_text(text)
    except Exception as exc:row.update(retrieval_error=type(exc).__name__)
    return row

def main():
    V2.mkdir(exist_ok=True);cohort=read_rows('cohort.jsonl');labels={r['event_key']:r for r in read_rows('outcome_labels_DO_NOT_PROMPT.jsonl')};packets=read_rows('checkpoints.jsonl');first={}
    for p in packets:first.setdefault(p['event_key'],p)
    path=V2/'timing_primary_sources.json'
    if path.exists():evidence=json.loads(path.read_text())
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:evidence=list(pool.map(primary,sorted({v[2] for v in POSITIVE.values()})))
        path.write_text(json.dumps(evidence,indent=2)+'\n')
    registry=[]
    for event in cohort:
        id=event['id'];key=event['event_key'];provider=labels[key]['resolution_date'][:10]
        if id in NEGATIVE_DEADLINES:
            deadline=NEGATIVE_DEADLINES[id];bound=min(deadline,provider);status='negative_deadline_screened';url=first[key]['definition_source_url'];note='Original question criteria reviewed for deadline and target. This is a pre-deadline timing screen, not an independent proof of absence or a final label audit.'
        else:bound,status,url,note=POSITIVE[id];bound=min(bound,provider) if bound else None
        registry.append({'event_key':key,'event_family':event['event_family'],'generation_before_utc':bound+'T00:00:00+00:00' if bound else None,'provider_recorded_day':provider,'timing_status':status,'boundary_precision':'Conservative whole UTC day; not an asserted exact public timestamp.','supporting_url':url,'review_note':note,'forecast_prompts_must_not_include_this_record':True,'final_training_temporal_approval':False,'residual_checks':['Independent label/target adjudication','Earlier decisive-signal review where applicable']})
    (V2/'timing_registry.json').write_text(json.dumps(registry,indent=2)+'\n');by_key={r['event_key']:r for r in registry};accepted=[];excluded=[]
    from prepare_training_checkpoints import eligible,parse
    for p in packets:
        audit=by_key[p['event_key']];bound=audit['generation_before_utc'];issues=[]
        if bound is None:issues.append('Event-wide timing/target quarantine')
        elif parse(p['information_cutoff_utc'])>=parse(bound):issues.append('At or after conservative outcome/signal boundary')
        if any(not eligible(s,p['information_cutoff_utc']) for s in p['factual_sources']+p['analyst_sources']+p.get('public_sources',[])):issues.append('Source cutoff violation')
        if issues:excluded.append({'checkpoint_id':p['checkpoint_id'],'event_key':p['event_key'],'reasons':issues,'timing_status':audit['timing_status']})
        else:
            # Boundary dates and post-outcome audit evidence stay outside model packets.
            accepted.append({**p,'research_timing_screen':'passed_conservative_screen','final_training_temporal_approval':False})
    for name,rows in [('screened_checkpoints.jsonl',accepted),('quarantined_checkpoints.jsonl',excluded)]:
        (V2/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
    summary={'input_checkpoints':len(packets),'screened_research_checkpoints':len(accepted),'quarantined_checkpoints':len(excluded),'events_with_screened_checkpoints':len({r['event_key'] for r in accepted}),'event_wide_quarantines':sum(r['generation_before_utc'] is None for r in registry),'training_temporal_approvals':0,'screen_is_not_label_adjudication':True}
    (V2/'timing_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
