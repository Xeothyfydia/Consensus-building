"""Use version-specific public IAEA reports for site-access chronology."""
from verify_diverse_elections import cached_fetch
from verify_simple_forecasting_events import BASE,rows,check_source
from curate_simple_event_verification import acquired,admit

def verify():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='metaculus:44230')
    june='https://www.iaea.org/sites/default/files/gov2026-33.pdf'
    september='https://www.iaea.org/sites/default/files/gov2026-50.pdf'
    statement='https://vienna.mission.gov.au/vien/BoG2026_September_Iran.html'
    for url,purpose in [(june,'pre_forecast_background'),(september,'official_outcome'),(statement,'official_outcome_corroboration')]:cached_fetch(url,purpose)
    background=acquired(june,['GOV/2026/33','Date: 4 June 2026','Derestricted 10 June 2026','On 1–3 June 2026, the Agency, with Iran’s cooperation, conducted an inspection and DIV at BNPP','Nor has the Agency had access to any of those other facilities and LOF to conduct in-field verification activities.'])
    background.update(availability_kind='versioned_public_document',document_identity='IAEA GOV/2026/33, dated 4 June 2026, derestricted 10 June 2026',publication_date_quote='Derestricted 10 June 2026',available_at_utc='2026-06-11T00:00:00Z')
    check_source(background,original['forecast_as_of_utc'])
    outcome=acquired(september,['GOV/2026/50','Date: 1 September 2026','Derestricted 9 September 2026','Nor has the Agency had access to any of those facilities and LOF to conduct in-field verification activities.','During this reporting period, the Agency has neither received information from Iran regarding the status of its declared nuclear material, facilities and LOF for safeguards purposes nor had access to any of those facilities and LOF to conduct in-field verification activities.'])
    corroboration=acquired(statement,['9 September 2026','The Agency has not been able to access any of Iran’s declared nuclear facilities'])
    for source in [outcome,corroboration]:check_source(source)
    claims=[dict(text='The IAEA’s version-specific report GOV/2026/33 was dated June 4, 2026 and explicitly made public on June 10, before the July 19 forecast. It records an agency inspection and design-information verification at Bushehr on June 1–3, while reporting no in-field verification access to the other declared facilities during that reporting period. Bushehr is not one of the three sites named in this question. The report’s public-release date, rather than its earlier document date, establishes availability.',source_ids=[background['source_id']]),dict(text='The target requires an actual IAEA on-site inspection after June 30 and before September 1 at Fordow, Natanz or the Isfahan Nuclear Technology/Research Center. Satellite observation, promised access, negotiations about inspections, document exchanges and a visit to Bushehr alone do not qualify. The older June access situation is background for a future July–August inspection window; it is not by itself proof of the later outcome.',source_ids=[background['source_id']])]
    return admit(original['event_key'],[background],claims,[outcome,corroboration],'2026-09-01T00:00:00Z',
        'The original target is actual on-site access during the specified July–August window at any of three named sites. The September 1 IAEA report directly describes no in-field verification access to declared facilities during its reporting period, with the September 9 government statement corroborating continuing lack of access. Bushehr visits and future plans are not substituted.',
        'IAEA GOV/2026/50, dated September 1 and derestricted September 9, states that it had no access to the declared facilities for in-field verification during the reporting period. The September 9 CANZ statement confirms the agency could not access Iran’s declared facilities. These support No for the July–August window. The earlier Bushehr inspection and planned mid-September Bushehr work do not satisfy a named-site inspection before September 1.',
        'A public, fixed-version pre-forecast IAEA report supplies first-hand prior access/verification context and the important Bushehr-versus-named-sites distinction. Its derestriction date is explicitly retained.',
        limits=['Outcome evidence is the agency’s published access report, not a claim to observe inspection teams independently.', 'No inference about weapons development or current inventory quantities is needed or included.', 'The September report and later diplomatic statement are outcome-only and never enter the forecast packet.', 'Historical availability is established by version identity and explicit public-release notice, not a separately recovered Wayback capture.'],context_level='primary_pre_forecast_safeguards_access_context',label_evidence_kind='primary_document')

if __name__=='__main__':verify()
