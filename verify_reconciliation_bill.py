"""Actual Senate passage is distinct from instructions and procedural motions."""
from xml.etree import ElementTree as ET
from verify_diverse_elections import cached_fetch
from verify_simple_forecasting_events import BASE,ROOT,rows,check_source
from curate_simple_event_verification import acquired,admit

def verify():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='metaculus:43167')
    cbo='https://www.cbo.gov/system/files/2026-05/HSGAC-and-Judiciary-Reconciliation.pdf'
    vote='https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00163.xml'
    cached_fetch(cbo,'pre_forecast_background');record=cached_fetch(vote,'official_bill_passage_outcome')
    background=acquired(cbo,['May 5, 2026','As posted online on May 4, 2026','S. Con. Res. 33, the Concurrent Resolution on the Budget for Fiscal Year 2026, instructed the Senate Committee on Homeland Security and Governmental Affairs (HSGAC) and the Senate Committee on the Judiciary to recommend legislative changes','The bill would directly appropriate funds for the Department of Homeland Security (DHS) and the Department of Justice (DOJ) in keeping with those instructions.'])
    background.update(availability_kind='versioned_public_document',document_identity='CBO May 5, 2026 cost estimate for HSGAC/Judiciary reconciliation recommendations posted May 4, publication 62413',publication_date_quote='May 5, 2026',available_at_utc='2026-05-07T00:00:00Z')
    check_source(background,original['forecast_as_of_utc'])
    doc=ET.fromstring((ROOT/record['payload_file']).read_bytes())
    assert [doc.findtext(k) for k in ['congress','session','congress_year','vote_number']]==['119','2','2026','163']
    assert doc.findtext('document/document_name')=='S. 2'
    assert doc.findtext('vote_question_text')=='On Passage of the Bill S. 2'
    assert doc.findtext('vote_result_text')=='Bill Passed (52-47)'
    assert doc.findtext('vote_date').startswith('June 5, 2026,')
    assert 'provide for reconciliation' in doc.findtext('vote_document_text')
    outcome=acquired(vote,['June 5, 2026','On Passage of the Bill S. 2','Bill Passed (52-47)','An original bill to provide for reconciliation pursuant to title II of S. Con. Res. 33.'])
    check_source(outcome)
    claims=[dict(text='The Congressional Budget Office’s fixed May 5, 2026 estimate reviews reconciliation recommendations posted by the Senate Homeland Security and Governmental Affairs and Judiciary committees on May 4. It says the FY2026 budget resolution, S.Con.Res.33, instructed those committees to recommend legislation and describes proposed direct appropriations to DHS and DOJ. This document was available before the May 10 forecast. Its estimate and proposed legislative text are not evidence that the full Senate had already passed the bill.',source_ids=[background['source_id']]),dict(text='The frozen question requires the Senate to pass a budget reconciliation bill after April 11 and before July 4, 2026. Adoption of a budget resolution with reconciliation instructions, committee approval, a motion to proceed, cloture or an amendment vote is not final passage of that bill. House passage and presidential signature are separate subsequent stages and are not required by this target.',source_ids=[background['source_id']])]
    return admit(original['event_key'],[background],claims,[outcome],'2026-06-05T00:00:00Z',
        'The official Senate XML identifies S.2 as a reconciliation bill pursuant to S.Con.Res.33 and records the question as passage of the bill, with a passed result. This is not a budget resolution or a preliminary procedural vote.',
        'Senate roll-call 163 of the 119th Congress, second session, records S.2 passing 52–47 on June 5, 2026. That is after the May 10 forecast and within the frozen April 11–July 4 window, directly supporting the original Yes label without relying on later enactment.',
        'The version-specific CBO estimate supplies contemporary committee, budget-instruction and proposed funding context before the forecast, while clearly distinguishing proposal and final passage.',
        limits=['The CBO estimate concerns the May 4 version; it is not treated as an estimate of the final June text or final enacted totals.', 'The official vote calendar date is used; a Congressional Record legislative-day heading is not substituted for it.', 'Historical availability is established by the dated fixed estimate, not a separately recovered Wayback capture.', 'No original crowd probability, observation date or label is changed.'],context_level='primary_pre_forecast_reconciliation_context',label_evidence_kind='primary_document')

if __name__=='__main__':verify()
