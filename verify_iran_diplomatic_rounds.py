"""Senior in-person talks and named attendance are separate contract targets."""
from verify_diverse_elections import historical, exact_native, cached_fetch
from curate_simple_event_verification import acquired, admit
from verify_simple_forecasting_events import BASE, rows, check_source

def senior_round():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='polymarket:0xe7a464eaf3aa5f378aeb08cef1d23ddb58f75b46aba414e8b66a2a451f168a7d')
    background,_=historical('2025–2026 Iran–United States negotiations',original['forecast_as_of_utc'])
    background['support_quotes']=["* '''[[Islamabad Talks]]:''' April 11–12, 2026", "* '''[[Islamabad Memorandum]]:''' June 17, 2026", "* '''First Technical Talks:''' June 21, 2026", "* '''Second Technical Talks:''' June 28, 2026", '** Special Envoy [[Steve Witkoff]]', '[[Iranian Minister of Foreign Affairs|Iranian minister of foreign affairs]] [[Abbas Araghchi]]']
    check_source(background,original['forecast_as_of_utc'])
    url='https://www.investing.com/news/commodities-news/hope-for-progress-after-us-iran-hold-first-shuttle-talks-in-months-4912555'
    cached_fetch(url,'outcome_chronology_corroboration')
    reporting=acquired(url,['Sept 23 (Reuters)', 'first known indirect talks on Tuesday since a ceasefire collapsed in July', 'Abbas Araqchi', 'Steve Witkoff and Jared Kushner'])
    check_source(reporting)
    outcome,market=exact_native(original)
    claims=[
        dict(text='The pinned pre-September-13 negotiations overview records the April 11–12 Islamabad talks, a June 17 memorandum and sessions it labels first and second technical talks on June 21 and 28. It identifies Steve Witkoff as a US special envoy and Abbas Araghchi as Iran’s foreign minister. Those earlier rounds provide background; their dates are not evidence that a new round has already happened after the market’s August creation.',source_ids=[background['source_id']]),
        dict(text='The frozen target requires a new formal senior-level in-person US–Iran peace-talks round by March 31, 2027 at 11:59 PM Eastern. Authorized indirect diplomacy via mediators can qualify even when the two delegations are not in one room. Follow-on technical/working-level talks alone, calls, remote meetings, incidental encounters and ceremonial appearances do not qualify. Starting a qualifying round is distinct from achieving a final agreement. The older June technical sessions are not automatically counted as this new round.',source_ids=[background['source_id']]),
    ]
    return admit(original['event_key'],[background],claims,[outcome,reporting],'2026-09-22T00:00:00Z',
        'Exact native condition, question and full frozen criteria match a new senior-level in-person round, including authorized indirect mediation and exclusion of technical follow-up. A final peace deal and presidential face-to-face meeting are not required.',
        'The exact native contract is closed and UMA-resolved Yes. Reuters’ September 23 report describes the previous day’s New York indirect talks involving Iran’s foreign minister and US envoys Witkoff and Kushner through mediators, as the first known indirect talks since the July ceasefire collapse. This corroborates a qualifying September 22 round after the September 13 forecast and before the March 2027 deadline. No final agreement is inferred.',
        'Pinned pre-forecast negotiating history, named official roles and technical-versus-senior distinction establish process context. The later round’s date and participants remain label-side evidence only.',
        limits=['Historical diplomatic-process context rather than a complete negotiating dossier.', 'The historical overview’s June technical labels are preserved as source descriptions; they are not used to rewrite the frozen reference to a June 22 round.', 'Native settlement is corroborated by Reuters reporting, not by inspection of a signed diplomatic record.', 'The market metadata endDate is not substituted for the written March 31 Eastern-time deadline.', 'A March 2027 deadline does not make the positive outcome future: the reviewed qualifying meeting occurred in September 2026.'],context_level='historical_senior_and_technical_diplomacy_context',label_evidence_kind='native_platform_settlement')

def vance_attendance():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'J.D. Vance attend the next US x Iran' in r['question'])
    background,_=historical('2025–2026 Iran–United States negotiations',original['forecast_as_of_utc'])
    background['support_quotes']=['On April 11, Vance, Witkoff, and Kushner arrived in [[Islamabad]] for [[Islamabad Talks|peace talks]]. The Iranian delegation included Araghchi and Ghalibaf.', 'On April 12, Vance left, saying that the negotiations produced no agreement.', 'On March 30, the Iranian foreign ministry acknowledged they had been holding indirect talks with the US through Pakistani intermediaries.']
    check_source(background,original['forecast_as_of_utc'])
    official_url='https://www.eda.admin.ch/en/memorandum-of-understanding-between-the-usa-and-iran'
    cached_fetch(official_url,'official_outcome_corroboration')
    official=acquired(official_url,['21.06.2026', 'delegations in Switzerland, at the Bürgenstock, led on the US side by Vice-President J.D. Vance', 'intensive diplomatic talks'])
    check_source(official)
    outcome,market=exact_native(original)
    claims=[
        dict(text='The pinned pre-June-7 negotiations overview records Vance, Witkoff and Kushner arriving in Islamabad for peace talks on April 11, 2026, with Araghchi and Ghalibaf in Iran’s delegation. It records Vance leaving on April 12 saying no agreement had resulted. It also describes earlier indirect diplomacy through Pakistani intermediaries. Those past sessions establish roles and mediation precedents; they are not attendance at the next meeting after this market’s April 14 creation.',source_ids=[background['source_id']]),
        dict(text='The frozen contract requires Vance’s physical presence and active participation at the next deliberate official US–Iran diplomatic meeting before June 30 at 11:59 PM Eastern. An authorized indirect in-person meeting can qualify; calls, remote participation, chance encounters and merely being announced as a delegate cannot. Attendance during any part of a multi-day next meeting is sufficient. A final agreement is not required, and attendance at an earlier round is not automatically carried forward.',source_ids=[background['source_id']]),
    ]
    return admit(original['event_key'],[background],claims,[outcome,official],'2026-06-21T00:00:00Z',
        'Exact native condition, question and full frozen criteria match Vance physically attending and actively participating at the next qualifying in-person diplomatic meeting, including authorized mediation and multi-day attendance.',
        'The exact market is closed and UMA-resolved Yes. Switzerland’s FDFA June 21–22 event record identifies the US delegation at Bürgenstock as led by Vice-President Vance, describes his on-site diplomatic discussions and confirms the US–Iran talks. This corroborates the June 21 attendance after the June 7 forecast and before the June 30 deadline; the April talks are not used as outcome proof.',
        'Pinned April negotiating/attendance and mediation history establishes the named official’s prior role while distinguishing it from future physical participation.',
        limits=['Historical negotiating-role context, not an exhaustive pre-meeting travel or scheduling dossier.', 'The live official event record is used only for outcome corroboration, never as pre-forecast background.', 'Native settlement and host-government reporting corroborate the result; no private participant log is inspected.', 'The stored crowd probability and observation date remain unchanged.'],context_level='historical_named_diplomatic_participation_context',label_evidence_kind='primary_document_and_native_settlement')

def witkoff_attendance():
    inputs=rows(BASE/'event_inputs.jsonl')
    original=next(r for r in inputs if 'Steve Witkoff attend the next US x Iran' in r['question'])
    assert original['resolution_criteria']==next(r for r in inputs if 'J.D. Vance attend the next US x Iran' in r['question'])['resolution_criteria']
    background,_=historical('2025–2026 Iran–United States negotiations',original['forecast_as_of_utc'])
    background['support_quotes']=['** Special Envoy [[Steve Witkoff]]', 'On April 11, Vance, Witkoff, and Kushner arrived in [[Islamabad]] for [[Islamabad Talks|peace talks]]. The Iranian delegation included Araghchi and Ghalibaf.', 'On April 12, Vance left, saying that the negotiations produced no agreement.', 'On March 30, the Iranian foreign ministry acknowledged they had been holding indirect talks with the US through Pakistani intermediaries.']
    check_source(background,original['forecast_as_of_utc'])
    url='https://www.wbur.org/news/2026/06/21/vance-and-iranian-officials-arrive-in-switzerland-to-launch-talks-on-tehrans-nuclear-program'
    cached_fetch(url,'attendance_outcome_corroboration')
    reporting=acquired(url,['joined by special envoy Steve Witkoff and Jared Kushner', "for Sunday's talks.", 'Witkoff and Kushner were on the ground in Switzerland ahead of Vance'])
    check_source(reporting)
    outcome,market=exact_native(original)
    claims=[
        dict(text='The pinned pre-June-7 overview identifies Steve Witkoff as a US special envoy and records him joining Vance and Kushner for Islamabad talks on April 11, 2026, with Araghchi and Ghalibaf in Iran’s delegation. It records Vance leaving the next day without an agreement and earlier indirect diplomacy through Pakistani intermediaries. These establish Witkoff’s earlier negotiating role, not his attendance at a future session.',source_ids=[background['source_id']]),
        dict(text='The frozen question requires Witkoff to be physically present and actively participating in the next qualifying official US–Iran diplomatic meeting by June 30 at 11:59 PM Eastern, including authorized indirect in-person diplomacy. Prior participation, a prospective delegation list, calls, remote participation or mere greetings do not suffice. Participation at any part of the same multi-day next round counts; the contract is not restricted to a newly convened senior round under the separate later-deadline question.',source_ids=[background['source_id']]),
    ]
    return admit(original['event_key'],[background],claims,[outcome,reporting],'2026-06-21T00:00:00Z',
        'Exact native condition, full question and complete frozen attendance criteria match Steve Witkoff, with criteria identical to the separately reviewed Vance contract. The named person and original platform probability remain distinct.',
        'The exact contract is closed and UMA-resolved Yes. WBUR’s June 21 report places Witkoff on the ground in Switzerland with the US negotiating team for the Sunday talks. This corroborates presence at the qualifying round; the native adjudication supplies the contract’s active-participation outcome, rather than inferring attendance solely from Vance’s presence or an earlier April role.',
        'Pinned named-envoy, earlier negotiating and indirect-mediation context distinguishes prior role, expected presence and the exact future attendance condition.',
        limits=['Historical negotiating-role context, not a complete pre-meeting itinerary dossier.', 'The WBUR report corroborates on-site participation context; native settlement supplies the final active-participation adjudication, not a private participant-log audit.', 'The source’s forward-looking planning language is not independently treated as proof of completed negotiations.', 'Related attendance questions share the existing family and are not independent events.'],context_level='historical_named_diplomatic_participation_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':
    import sys
    {'senior':senior_round,'vance':vance_attendance,'witkoff':witkoff_attendance}[sys.argv[1]]()
