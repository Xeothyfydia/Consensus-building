"""Party/federation seat plurality is not presidential or coalition control."""
from verify_diverse_elections import historical,exact_native
from verify_simple_forecasting_events import BASE,rows,check_source
from curate_simple_event_verification import admit

def context(original):
    system,_=historical('2026 Brazilian general election',original['forecast_as_of_utc'])
    system['support_quotes']=['| election_date = 4 October 2026','All 513 members of the [[Chamber of Deputies (Brazil)|Chamber of Deputies]] (federal deputies) are elected from 27 multi-member constituencies corresponding to the states and the Federal District','These elections are held using [[open list]], [[proportional representation]]','| party1         = Liberal Party (Brazil, 2006)','| party2         = Progressive Union (Brazil)']
    federation,_=historical('Progressive Union (Brazil)',original['forecast_as_of_utc'])
    federation['support_quotes']=['| native_name      = União Progressista','| abbreviation     = UPB','| founded          = {{start date|2025|04|29|df=y}}','| registered       = {{start date|2026|03|26|df=y}}', "The '''Progressive Union Federation''' ({{langx|pt|Federação União Progressista}}, '''UPB''') is an electoral and parliamentary group formed by [[Brazil Union]] and [[Progressistas]]."]
    for source in [system,federation]:check_source(source,original['forecast_as_of_utc'])
    return system,federation

def verify_pl():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'Partido Liberal (PL) hold the most seats' in r['question'])
    system,federation=context(original)
    claims=[dict(text='The pinned pre-August-30 election overview schedules the federal election for October 4, 2026 and describes all 513 Chamber of Deputies seats being contested in 27 multi-member constituencies for the states and Federal District, using open-list proportional representation. It lists the Liberal Party and Progressive Union among competing parliamentary entities. Federal Chamber seats are distinct from Senate seats, state legislative seats and presidential votes.',source_ids=[system['source_id']]),dict(text='A separately pinned historical profile identifies UPB as the Progressive Union federation of Brazil Union and Progressistas, founded in April 2025 and registered in March 2026. A named electoral federation is a different counting unit from a broader governing coalition. This PL contract asks for the greatest seat total held by a party or electoral federation as a result of the new election; it excludes adding seats of a coalition merely allied to that entity and uses abbreviation order to break a tie. Existing-seat counters, which differ between the two historical pages, are not copied or treated as election results.',source_ids=[federation['source_id']])]
    outcome,market=exact_native(original)
    return admit(original['event_key'],[system,federation],claims,[outcome],'2026-10-04T00:00:00Z',
        'Exact native condition, full question and entire frozen criteria match PL holding the greatest resulting Chamber seat total, compared with other parties or electoral federations. The target is not a Senate, presidential or broad-coalition result, and the alphabetical abbreviation tie-break is retained.',
        f'The exact contract is closed and UMA-resolved with terminal vector {market["outcomePrices"]}, agreeing with the original provider label. No precise seat total is inferred from this binary settlement.',
        'Two pinned historical sources establish election date/system/chamber, competing entity identities and the federation-versus-coalition distinction before the forecast.',
        limits=['Historical institutional and federation context, not an exhaustive congressional campaign/poll dossier.', 'Differing current-seat fields are omitted rather than reconciled without further evidence.', 'Native contract settlement verified, not an independent official seat-by-seat count audit.', 'The original public historical crowd probability and observation timestamp are retained.'],context_level='historical_chamber_and_federation_context',label_evidence_kind='native_platform_settlement')

def verify_upb():
    inputs=rows(BASE/'event_inputs.jsonl')
    original=next(r for r in inputs if 'Federação União Progressista (UPB) hold the most seats' in r['question'])
    assert original['resolution_criteria']==next(r for r in inputs if 'Partido Liberal (PL) hold the most seats' in r['question'])['resolution_criteria']
    system,federation=context(original)
    claims=[dict(text='The pinned pre-August-30 overview schedules the federal Chamber election for October 4, 2026. It describes 513 federal deputies elected across 27 multi-member constituencies under open-list proportional representation and lists PL and Progressive Union among the parliamentary entities. The Chamber is a separate electoral target from the federal Senate, state assemblies and the presidency.',source_ids=[system['source_id']]),dict(text='The pinned federation profile identifies Federação União Progressista, abbreviated UPB, as an electoral/parliamentary grouping of Brazil Union and Progressistas, founded April 29, 2025 and registered March 26, 2026. The question counts the named federation’s resulting Chamber seats as one entity, not a larger post-election governing alliance. It asks for seat plurality, not whether either component alone is largest, whether the federation wins most popular votes or whether its preferred presidential candidate wins. The frozen abbreviation-based tie-break remains applicable. Differing pre-election seat counters are excluded.',source_ids=[federation['source_id']])]
    outcome,market=exact_native(original)
    return admit(original['event_key'],[system,federation],claims,[outcome],'2026-10-04T00:00:00Z',
        'Exact native condition, title and complete frozen rules match the named UPB federation holding the most resulting Chamber seats. Criteria match the separately reviewed PL contract, with the federation/component/coalition distinction and alphabetical tie-break preserved.',
        f'The exact contract is closed and UMA-resolved with vector {market["outcomePrices"]}, agreeing with the original provider label. The No result is not used to invent a precise UPB seat total.',
        'Pinned electoral mechanics and federation identity/registration context establish the named counting unit and target before the forecast.',
        limits=['Historical institutional/federation context, not a full congressional polling or campaign dossier.', 'Current-seat counters differ between historical pages; neither is copied as a numerical baseline.', 'Native platform settlement verified, not an independent official recount.', 'PL and UPB questions concern the same Chamber election and remain in the same conservative family.'],context_level='historical_chamber_and_federation_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':
    import sys
    {'pl':verify_pl,'upb':verify_upb}[sys.argv[1]]()
