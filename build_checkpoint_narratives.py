"""Build source-cited, checkpoint-specific narratives without a model or outcome labels.
Argument weights express editorial priority, never proof or calibrated probability.
"""
import collections
import datetime as dt
import json
from pathlib import Path
from perspective_weighting import POLICY,opinion_weight,weighted_probability
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'
FRAMES={
'24819':('Prompt USMCA extension requires agreement at the review, not simply continued operation of the treaty.','Separate three-country written extension from annual reviews and later renegotiation.'),
'37523':('The relevant ceasefire is the limited US–Houthi bargain, within a much wider conflict.','Separate attacks on US targets from attacks on Israel or non-US shipping.'),
'38940':('Recognition depends on individual EU governments; EU assistance does not count as national recognition.','A two-thirds threshold concerns member-state decisions, not the popularity of Palestinian statehood.'),
'40695':('The chair term and the Board governor term are separate offices.','Chair pro tempore service and confirmation delays may matter under the exact criteria.'),
'41206':('An IPO may involve confidential draft submissions before public SEC filings.','Distinguish IPO preparations, a draft filing and the specific public registration milestone.'),
'42088':('The case pits political-speech arguments against anti-circumvention rules and precedent.','Jurisdictional dismissal, narrow relief and a broad merits ruling are distinct paths.'),
'43167':('Reconciliation offers an expedited Senate route but requires prior budget instructions and party agreement.','Procedural eligibility is different from passage of the particular bill.'),
'43283':('Waymo expansion involves regulatory approval, planned coverage and actual rider availability.','Neither a permit nor a company expansion target alone proves an open service area.'),
'43452':('A summit requires political incentives, agreement on format and actual leader attendance.','An invitation or negotiating contact is different from an in-person meeting.'),
'40701':('AI music can gain attention without meeting the specific Billboard Hot 100 criterion.','Separate a platform’s viral ranking from chart eligibility and an actual chart entry.'),
'40730':('A Labour leadership challenge must satisfy party rules before a contest takes place.','Dissatisfaction and rumors are different from nominations and a formally triggered election.'),
'40967':('Party pressure and ministerial resignations can weaken a prime minister without immediately ending the premiership.','Separate leadership-contest developments from the date a prime minister actually leaves office.'),
'43494':('Grid-capacity constraints can produce delays or formal restrictions on new data-center connections.','Distinguish discussion, utility decisions and qualifying state-level restrictions.'),
'43841':('OpenAI can preserve an IPO option through confidential submission while postponing a public filing.','A confidential draft S-1 does not automatically satisfy a public S-1 question.'),
'43881':('Direct-meeting offers may serve diplomatic and domestic audiences even when a summit is unlikely.','Distinguish strategic signaling and public proposals from an accepted, completed meeting.'),
'43911':('US–India negotiations balance tariff access, agricultural politics and the possibility of phased agreements.','Optimism about an eventual deal does not establish finalization before the deadline.'),
'44230':('Nuclear inspections depend on specific sites, access permissions and verified visits amid conflicting official statements.','A diplomatic pledge is different from an IAEA team entering a named site.'),
'44358':('Pilot-zone deployment links Israeli withdrawal, Lebanese army presence and contested local implementation.','Compare central-government announcements with statements from local officials and actual deployment.'),
'43709':('Starlink’s India rollout depends on multiple security, investment and spectrum decisions.','Regulatory permission and trial spectrum differ from the website showing commercial availability.'),
'44919':('US deliberations over JNIM strikes interact with Malian sovereignty, Russian presence and regional security threats.','Officials considering force and community speculation are not evidence that an attack occurred.'),
'44913':('Toronto polling reflects voter intention, turnout assumptions and candidate choices during a local campaign.','A vote share is not a probability of winning; reports of the same poll share one underlying observation.'),
'43304':('Russian hardship and recruitment pressures can create grievances while repression and managed institutions inhibit mobilization.','Grievances, isolated protests and a nationwide uprising are different events.'),
'40238':('Census policy disputes concern population coverage, privacy and demographic data, alongside a long operational timetable.','Separate a 2026 census test or a proposal about 2030 from a completed new national count.'),
'CONTROLS-2026-D':('Senate control depends on the state map, candidate quality, turnout and national conditions.','Keep conditional seat projections, individual polls and model probabilities distinct.')}

def public_views(sources):
    result=[]
    for s in sources:
        for c in s.get('public_commentary',[]):
            result.append({'source_id':s['source_id'],'archive_url':s['archive_url'],'capture_timestamp':s['capture_timestamp'],**c,'opinion_weight':1.0,'weight_basis':'Comment-level expertise not verified; do not inherit the author or publisher’s expert status.','representative_of_population':False})
        if s.get('source_class')=='public_commentary' and not s.get('public_commentary'):
            result.append({'source_id':s['source_id'],'archive_url':s['archive_url'],'capture_timestamp':s['capture_timestamp'],'speaker':s.get('author') or 'Unverified contributor','view':s['summary'],'reason':s['published_reasons'],'opinion_weight':1.0,'identity_verified':False,'representative_of_population':False})
    return result

def build(p):
    sources=p['factual_sources']+p['analyst_sources']+p.get('public_sources',[])
    topic,distinction=FRAMES[p['event_key'].split(':',1)[1]]
    ordered=sorted(p['factual_sources'],key=lambda s:s['capture_timestamp'])
    timeline=[{k:s.get(k) for k in ['source_id','publication_date','capture_timestamp','summary','archive_url','independence_group','limitations']} for s in ordered]
    analyses=[]
    for s in sorted(p['analyst_sources'],key=lambda s:(-opinion_weight(s),s['source_id'])):
        analyses.append({k:s.get(k) for k in ['source_id','author','summary','published_reasons','counterarguments','commentator_tier','expertise_evidence','independence_group','archive_url','capture_timestamp','limitations']})
        analyses[-1]['opinion_weight']=opinion_weight(s)
    public=public_views(sources)
    # No entry is promoted to an audited probability merely because the text
    # mentions a number. Current expert target matching remains unapproved.
    numerical=weighted_probability([])
    return {'checkpoint_id':p['checkpoint_id'],'event_key':p['event_key'],'information_cutoff_utc':p['information_cutoff_utc'],'question':p['question'],'resolution_criteria':p['resolution_criteria'],'narrative_frame':topic,'critical_distinction':distinction,'documented_developments':timeline,'analyst_perspectives':analyses,'public_perspectives':public,'weighting_policy':POLICY,'weighting_scope':'Priority for independently sourced opinions; not a vote on factual truth. Do not multiply a source’s influence by the number of reposts or comments.','experimental_weighted_probability':numerical,'recorded_crowd_proxy':p['human_consensus']['crowd_proxy'],'public_representativeness':'Convenience sample of accessible historical statements; not a public-opinion survey.','coverage_gaps':p['coverage']['blockers']+([] if public else ['No reviewed pre-cutoff public commentary at this checkpoint.']),'training_ready':False,'actual_event_timing_audit':'pending','outcome_labels_used':False,'synthesis_method':'Deterministic assembly of reviewed paraphrases, attributed views and question-specific framing; no model inference.'}

def markdown(r):
    lines=['# '+r['question'],'','Information cutoff: '+r['information_cutoff_utc'],'',r['narrative_frame'],'',r['critical_distinction'],'','## Documented developments','']
    for s in r['documented_developments']:
        lines.append('- '+s['summary']+' [Archived source]('+s['archive_url']+') — captured '+s['capture_timestamp']+'.')
    if not r['documented_developments']:lines.append('No reviewed factual archive is available at this checkpoint.')
    lines+=['','## Analyst perspectives','']
    for s in r['analyst_perspectives']:
        lines.append('- '+(s['author'] or 'Attributed published analysis')+' (priority '+str(s['opinion_weight'])+', '+str(s['commentator_tier'])+'): '+s['summary']+' [Archive]('+s['archive_url']+').')
        if s['counterarguments']:lines.append('  Limits or counterarguments: '+'; '.join(s['counterarguments']))
    if not r['analyst_perspectives']:lines.append('No reviewed analyst commentary is available at this checkpoint.')
    lines+=['','## Public and stakeholder perspectives','']
    for s in r['public_perspectives']:
        reason=s['reason'] if isinstance(s['reason'],str) else '; '.join(s['reason'])
        lines.append('- '+s['speaker']+' (priority 1): '+str(s['view'])+'. '+reason+' [Archive]('+s['archive_url']+').')
    if not r['public_perspectives']:lines.append('No reviewed public commentary is available at this checkpoint. Search leads remain excluded until archived content is reviewed.')
    lines+=['',r['public_representativeness'],'','## Limits','', 'Priority weights are experimental: verified subject experts 3, institutional specialists 2, and unverified commentary 1. These weights rank arguments; they do not turn qualitative statements into numerical forecasts.','', 'No new weighted expert probability is published without at least two independently audited exact-target numerical expert forecasts.','']
    lines += ['- '+gap for gap in r['coverage_gaps']]
    return '\n'.join(lines)+'\n'

def main():
    packets=[json.loads(s) for s in (DATA/'checkpoints.jsonl').read_text().splitlines()];records=[build(p) for p in packets]
    (DATA/'checkpoint_narratives.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
    folder=DATA/'event_narratives';folder.mkdir(exist_ok=True);latest={}
    for r in records:latest[r['event_key']]=r
    for key,r in latest.items():(folder/(key.replace(':','-')+'.md')).write_text(markdown(r))
    summary={'checkpoint_narratives':len(records),'event_narratives':len(latest),'checkpoints_with_public_perspectives':sum(bool(r['public_perspectives']) for r in records),'events_with_public_perspectives':len({r['event_key'] for r in records if r['public_perspectives']}),'events_with_analyst_perspectives':len({r['event_key'] for r in records if r['analyst_perspectives']}),'reviewed_sources':len((DATA/'reviewed_sources.jsonl').read_text().splitlines()),'new_model_calls':0,'training_ready':0,'expert_weight_policy_validated':False}
    reviewed=[json.loads(line) for line in (DATA/'reviewed_sources.jsonl').read_text().splitlines()]
    checks=[]
    for filename in ['perspective_archive_acquisition.json','public_archive_acquisition.json','perspective_gap_acquisition.json']:
        path=DATA/filename
        if path.exists():checks.extend(json.loads(path.read_text()))
    summary.update(previous_reviewed_sources=38,additional_unique_reviewed_sources=len(reviewed)-38,events_with_reviewed_sources=len({s['event_id'] for s in reviewed}),additional_archive_checks=len(checks),additional_payloads_retrieved=sum(bool(r.get('review_payload_file')) for r in checks),new_source_review_records=len(json.loads((DATA/'perspective_reviews.json').read_text())),public_reddit_payloads_approved=0,new_model_cost_usd=0.0)
    (DATA/'perspective_expansion_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
