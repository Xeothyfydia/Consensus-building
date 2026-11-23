"""House impeachment is not Senate conviction or removal."""
from verify_diverse_elections import historical, cached_fetch
from verify_simple_forecasting_events import BASE, rows, check_source
from curate_simple_event_verification import acquired, admit

def verify():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='metaculus:43505')
    background,_=historical('Sara Duterte',original['forecast_as_of_utc'])
    background['support_quotes']=['| office1 = Vice President of the Philippines','| term_start1 = June 30, 2022','| president1 = [[Bongbong Marcos]]','The [[Supreme Court of the Philippines|Supreme Court]] later unanimously nullified the complaint on July 25, 2025', 'and by May 2026, became the first Philippine official to be [[Second impeachment of Sara Duterte|impeached twice]].']
    check_source(background,original['forecast_as_of_utc'])
    factcheck='https://verafiles.org/articles/fact-check-old-clip-claiming-conviction-of-vp-sara-in-impeachment-trial-false'
    schedule='https://newsinfo.inquirer.net/2301305/senate-sets-vp-impeach-trial-schedule-for-september-november'
    cached_fetch(factcheck,'credible_outcome');cached_fetch(schedule,'outcome_corroboration')
    one=acquired(factcheck,['Sep 2, 2026','The Senate impeachment court has not yet issued a verdict on Duterte’s case as the trial is still ongoing.'])
    two=acquired(schedule,['September 08, 2026','The schedule of the impeachment trial of Vice President Sara Duterte from September to November was set'])
    for source in [one,two]:check_source(source)
    claims=[dict(text='The pinned pre-June-7 biography identifies Sara Duterte as Philippine vice president since June 30, 2022 under President Ferdinand Marcos Jr. It records the Supreme Court nullifying the earlier impeachment complaint in July 2025 and a new House impeachment by May 2026. The historical overview supplies procedural context, not a Senate verdict; conflicting reported House vote totals are not copied.',source_ids=[background['source_id']]),dict(text='The frozen question requires a Senate conviction on at least one impeachment article by the constitutionally required two-thirds majority before September 1, 2026. House impeachment, a committee recommendation of guilt, criminal proceedings and a pending Senate trial are distinct from conviction/removal. The earlier procedural nullification is not a finding of innocence or proof that the new proceeding cannot lead to conviction.',source_ids=[background['source_id']])]
    return admit(original['event_key'],[background],claims,[one,two],'2026-09-01T00:00:00Z',
        'The original criterion expressly permits credible sources and specifically requires Senate conviction before September 1. The September 2 fact-check directly says no verdict has been issued; September 8 reporting independently describes the same ongoing trial timetable.',
        'VERA Files reported on September 2 that the Senate had not issued a verdict and explained that an old House recommendation was being falsely presented as conviction. Inquirer reported September 8 scheduling for the continuing trial. These support the original No label at the September 1 deadline. Later changes to the trial’s vote-threshold interpretation do not retroactively create a conviction before this deadline.',
        'Pinned officeholder and successive-impeachment context distinguishes the existing House action, procedural rulings and the future Senate conviction target.',
        limits=['Credible-reporting evidence, not native Metaculus API verification or a direct Senate roll-call audit.', 'The attempted Supreme Court press-briefer retrieval returned HTTP 503 and is not cited as reviewed evidence.', 'Historical procedural context rather than a complete trial-evidence dossier.', 'The September 1 UTC exclusion bound is conservative for a June forecast; no precise local deadline hour is invented.'],context_level='historical_impeachment_and_procedural_context',label_evidence_kind='credible_reporting')

if __name__=='__main__':verify()
