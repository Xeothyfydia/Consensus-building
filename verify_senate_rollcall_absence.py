"""Exhaustive, identity-bound official roll calls for one fixed question window."""
import datetime as dt
import json
from xml.etree import ElementTree as ET
from verify_diverse_elections import historical,cached_fetch
from verify_simple_forecasting_events import ROOT,BASE,OUT,rows,digest,check_source
from curate_simple_event_verification import acquired,admit

INDEX='https://www.senate.gov/legislative/LIS/roll_call_lists/vote_menu_119_2.xml'
PREFIX='https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_'
START=dt.date(2026,7,10)
END=dt.date(2026,9,1)

def selected_rollcalls(body):
    doc=ET.fromstring(body)
    if [doc.findtext(k) for k in ['congress','session','congress_year']]!=['119','2','2026']:raise ValueError('Wrong official Senate session')
    index={};all_dates=[]
    for vote in doc.findall('./votes/vote'):
        number=int(vote.findtext('vote_number'))
        if number in index:raise ValueError('Duplicate official roll-call number')
        day=dt.datetime.strptime(vote.findtext('vote_date')+'-2026','%d-%b-%Y').date()
        index[number]=day;all_dates.append(day)
    if not index or set(index)!=set(range(1,max(index)+1)):raise ValueError('Incomplete official roll-call index')
    if max(all_dates)<END:raise ValueError('Index does not extend beyond the outcome deadline')
    selected={n:day for n,day in index.items() if START<day<END}
    if not selected:raise ValueError('No reviewed roll calls in target window')
    return selected

def member_vote(body,number,day):
    doc=ET.fromstring(body)
    if [doc.findtext(k) for k in ['congress','session','congress_year']]!=['119','2','2026'] or int(doc.findtext('vote_number'))!=number:raise ValueError('Roll-call identity/session mismatch')
    actual=dt.datetime.strptime(doc.findtext('vote_date').rsplit(',',1)[0].strip(),'%B %d, %Y').date()
    if actual!=day:raise ValueError('Roll-call date differs from index')
    members=[m for m in doc.findall('./members/member') if m.findtext('lis_member_id')=='S174']
    if len(members)!=1:raise ValueError('McConnell identity missing or duplicated')
    member=members[0]
    if [member.findtext(k) for k in ['first_name','last_name','state']]!=['Mitch','McConnell','KY']:raise ValueError('Senator name/state identity mismatch')
    result=member.findtext('vote_cast')
    if result not in {'Yea','Nay','Guilty','Not Guilty','Not Voting','Present'}:raise ValueError('Unknown senator vote category')
    return result

def verify_rollcall_sources(sources):
    """Recompute from source bytes on every export, not from an asserted summary."""
    def body(source):
        payload=(ROOT/source['payload_file']).read_bytes()
        if digest(payload)!=source['payload_sha256']:raise ValueError('Roll-call source hash mismatch')
        return payload
    indices=[s for s in sources if s['source_url']==INDEX]
    if len(indices)!=1:raise ValueError('Official index is missing or duplicated')
    expected=selected_rollcalls(body(indices[0]));records={}
    for source in sources:
        if source['source_url']==INDEX:continue
        if not source['source_url'].startswith(PREFIX) or not source['source_url'].endswith('.xml'):raise ValueError('Unexpected roll-call source')
        number=int(source['source_url'][len(PREFIX):-4])
        if number in records:raise ValueError('Duplicate roll-call proof')
        if number not in expected:raise ValueError('Roll call outside question window')
        records[number]=member_vote(body(source),number,expected[number])
    if set(records)!=set(expected):raise ValueError('Missing roll-call evidence within question window')
    return int(any(v in {'Yea','Nay','Guilty','Not Guilty'} for v in records.values()))

def retained_snapshot(source):
    """Keep this finite official register reproducible when the live index grows."""
    payload=(ROOT/source['payload_file']).read_bytes()
    if digest(payload)!=source['payload_sha256']:raise ValueError('Cannot retain altered official bytes')
    directory=OUT/'official_rollcall_snapshots_DO_NOT_PROMPT'
    directory.mkdir(exist_ok=True)
    target=directory/(source['payload_sha256']+'.xml')
    if target.exists() and target.read_bytes()!=payload:raise ValueError('Retained snapshot collision')
    target.write_bytes(payload)
    return dict(source,payload_file=str(target.relative_to(ROOT)))

def acquire_rollcalls():
    index=cached_fetch(INDEX,'official_rollcall_index')
    selected=selected_rollcalls((ROOT/index['payload_file']).read_bytes())
    sources=[retained_snapshot(acquired(INDEX,['119','2026']))]
    for offset,(number,day) in enumerate(sorted(selected.items()),1):
        url=PREFIX+f'{number:05d}'+'.xml'
        record=cached_fetch(url,'official_member_rollcall_outcome')
        if not record.get('payload_file'):raise ValueError('Stop: official roll-call retrieval unavailable')
        vote=member_vote((ROOT/record['payload_file']).read_bytes(),number,day)
        sources.append(retained_snapshot(acquired(url,['McConnell (R-KY)','Mitch','S174',vote])))
        if offset%10==0:print('Reviewed official roll calls:',offset,'of',len(selected),flush=True)
    result=verify_rollcall_sources(sources)
    path=OUT/'mcconnell_rollcall_check_DO_NOT_PROMPT.json'
    path.write_text(json.dumps(dict(event_key='metaculus:44547',start_exclusive=str(START),end_exclusive=str(END),rollcalls_checked=len(selected),derived_label=result,outcome_sources=sources),indent=2)+'\n')
    print('Complete official roll-call check:',len(selected),'records; derived label',result,flush=True)
    return sources

def verify():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='metaculus:44547')
    proof=json.loads((OUT/'mcconnell_rollcall_check_DO_NOT_PROMPT.json').read_text())
    sources=proof['outcome_sources']
    if verify_rollcall_sources(sources)!=0:raise ValueError('Official register does not support this candidate No label')
    background,_=historical('Mitch McConnell',original['forecast_as_of_utc'])
    background['support_quotes']=['| name               = Mitch McConnell','| state8             = [[Kentucky]]','| term_start8        = January 3, 1985','On July 12, McConnell released a photo of himself in the hospital with his wife and a statement that he had been hospitalized for a fall.', "won't be able to return to the Senate floor to vote quite yet", 'been able to move from hospital care to a rehabilitation center']
    check_source(background,original['forecast_as_of_utc'])
    claims=[dict(text='The pinned pre-August-2 biography identifies Mitch McConnell as Kentucky’s senator, in office since January 1985. It records his July 12, 2026 statement that he had been hospitalized after a fall, was moving to rehabilitation and was not ready to return to floor voting yet. This is a dated report of his own statement, not a medical prognosis or a guarantee that he could not return during August.',source_ids=[background['source_id']]),dict(text='The frozen question counts an official Senate roll-call vote dated after July 10 and before September 1 as Yea (written “Yay” in the question), Nay, Guilty or Not Guilty. Remaining a senator, making a statement, attending a committee, being recorded Not Voting or returning to work without casting a listed roll call is insufficient. The forecast is on August 2, so earlier July information is background and later August voting remains the target uncertainty.',source_ids=[background['source_id']])]
    return admit(original['event_key'],[background],claims,sources,'2026-09-01T00:00:00Z',
        'The criterion names the official Senate roll-call list for the 119th Congress, second session. The complete official index is filtered by vote date strictly after July 10 and before September 1; every selected vote is matched to its detailed XML and to senator S174, Mitch McConnell of Kentucky.',
        'All 39 official roll calls in the target window list McConnell as Not Voting. The official index extends beyond September 1 and has a complete contiguous numbering sequence; no selected detailed vote is missing or duplicated. Identity, session, vote number/date and allowed vote category are recomputed from hash-bound XML on every export. There is no qualifying Yea/Nay/Guilty/Not Guilty entry, directly supporting the original No label.',
        'A pinned pre-forecast identity and July statement provide the relevant absence/possible-return context. The label comes from the complete official roll-call register, not the health statement or a probability threshold.',
        limits=['This verifies roll-call voting in the exact frozen window, not all forms of Senate activity or medical fitness.', 'The official current register is label-side evidence only; it is not exposed to the model as historical background.', 'The question’s “Yay” is mapped to the Senate’s official “Yea” spelling; other categories are preserved.', 'Index completeness and per-vote identity checks are specific to this reviewed fixed-window question.'],context_level='historical_senator_absence_and_return_context',label_evidence_kind='primary_document')

if __name__=='__main__':
    import sys
    {'acquire':acquire_rollcalls,'verify':verify}[sys.argv[1]]()
