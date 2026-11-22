"""Sequential, manually scoped Israeli election reviews; no live wiki rendering."""
from verify_diverse_elections import historical, exact_native
from verify_simple_forecasting_events import BASE, rows, check_source
from curate_simple_event_verification import admit

SYSTEM = 'The 120 seats in the [[Knesset]] are elected by [[closed list]] [[proportional representation]] in a single nationwide constituency. The [[electoral threshold]] for the election is 3.25%.'
LIMITS = [
    'Historical secondary-source background, not a complete campaign or polling dossier.',
    'The historical overview has internally inconsistent timing/full-term wording; neither a full-term claim nor its dissolution chronology is copied.',
    'Native settlement verifies the contract label, not an independent official seat-count audit.',
    'Historical crowd-observation and forecast timestamps remain distinct; no replacement probability is estimated.',
]

def likud_seats():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Likud win 25-29' in r['question'])
    source, _ = historical('2026 Israeli legislative election', original['forecast_as_of_utc'])
    source['support_quotes'] = [SYSTEM, '| election_date = {{Start date|2026|10|27|df=y}}', '| party1 = Likud', '| leader1 = [[Benjamin Netanyahu]]', '| last_election1 = 32', "Gideon Sa'ar's New Hope signs agreement to rejoin Likud in next elections", "Ruling Likud party approves merger with Gideon Sa'ar's New Hope"]
    check_source(source, original['forecast_as_of_utc'])
    claims = [
        dict(text='The pinned pre-August-30 election overview scheduled the Israeli legislative election for October 27, 2026. It describes 120 Knesset seats elected by closed-list proportional representation in one national constituency, with a 3.25% threshold. It identifies Likud with Benjamin Netanyahu and records 32 seats in the prior 2022 election. That historical count is not a 2026 result or forecast.', source_ids=[source['source_id']]),
        dict(text='The same historical version cites March and August 2025 reports of New Hope agreeing to rejoin Likud and Likud approving that merger. This makes the supplied joint-list/merged-party rules relevant: the target counts all seats of the qualifying combined list. It asks for 25 through 29 seats inclusive, rather than becoming the largest party, reaching a governing majority or Netanyahu retaining the premiership. No current merged-seat total is inferred from the overview.', source_ids=[source['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source], claims, [outcome], '2026-10-27T00:00:00Z',
        'Exact condition, question and entire frozen criteria match; the inclusive 25–29 seat bracket and joint-list/merger treatment are preserved. Seat count is distinguished from government formation.',
        f'The exact native contract is closed and UMA-resolved with terminal vector {market["outcomePrices"]}, matching the original provider label.',
        'Dated background covers chamber, electoral system, threshold, scheduled vote, historical Likud strength and merger context, with problematic timing claims omitted.',
        limits=LIMITS, context_level='historical_election_and_government_context', label_evidence_kind='native_platform_settlement')

def otzma_seats():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Otzma win 8-9' in r['question'])
    source, _ = historical('2026 Israeli legislative election', original['forecast_as_of_utc'])
    source['support_quotes'] = [SYSTEM, '| election_date = {{Start date|2026|10|27|df=y}}', '| party7 = Otzma Yehudit', '| leader7 = [[Itamar Ben-Gvir]]', 'Otzma Yehudit exits coalition over Gaza deal', "Ben Gvir reappointed police minister as Knesset okays his party's return to government", 'The disqualification petitions against Otzma Yehudit, as well as Ben-Gvir and Gotliv, were rejected by the court on 4 October.']
    check_source(source, original['forecast_as_of_utc'])
    claims = [
        dict(text='The pinned pre-October-11 election overview schedules the Israeli vote for October 27, 2026, for all 120 Knesset seats. It describes closed-list proportional representation in a single nationwide constituency with a 3.25% threshold and identifies Otzma Yehudit with Itamar Ben-Gvir. These are pre-election institutional and party-identity facts.', source_ids=[source['source_id']]),
        dict(text='The historical version cites Otzma leaving the governing coalition over the Gaza ceasefire agreement in January 2025 and returning to government in March 2025. Coalition participation is background rather than this question’s target: the frozen contract counts eight or nine seats inclusive for Otzma or a qualifying joint/merged list, regardless of government formation. No historical/current Otzma seat total is asserted from the overview’s differently numbered fields.', source_ids=[source['source_id']]),
        dict(text='The same pre-forecast version records the Supreme Court rejecting disqualification petitions against Otzma Yehudit, Ben-Gvir and Gotliv on October 4. This reports a pre-election eligibility development already public before the forecast, not a later vote result or numerical seat forecast.', source_ids=[source['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source], claims, [outcome], '2026-10-27T00:00:00Z',
        'Exact native question, condition and full frozen criteria match the inclusive 8–9 seat range, including joint-list/merger treatment and fallback. Coalition membership is not substituted for election seats.',
        f'The contract is explicitly closed and UMA-resolved with terminal vector {market["outcomePrices"]}, agreeing with the provider label.',
        'Dated background supplies election schedule, chamber/system/threshold, party identity and coalition history; unverified numerical seat fields are excluded.',
        limits=LIMITS+['The overview’s historical/current Otzma seat fields are not used as a numerical baseline.'], context_level='historical_election_and_government_context', label_evidence_kind='native_platform_settlement')

def raam_seats():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if "Ra'am win exactly" in r['question'])
    source, _ = historical('2026 Israeli legislative election', original['forecast_as_of_utc'])
    source['support_quotes'] = [SYSTEM, '| election_date = {{Start date|2026|10|27|df=y}}', "| party9 = Ra'am", '| leader9 = [[Mansour Abbas]]', '| last_election9 = 5', "On 23 September, the CEC barred [[Ra'am]] and the [[Joint List]]", "Ra'am and the Joint List appealed their disqualifications to the Supreme Court on 29 September.", "The Supreme Court overturned the disqualifications of Ra'am, the Joint List and Cassif the same day.", 'High Court lets Arab parties run in election, reversing Central Election Committee ban', 'date=2 October 2026']
    check_source(source, original['forecast_as_of_utc'])
    claims = [
        dict(text='The pinned pre-October-11 overview schedules the election for October 27, 2026, with 120 Knesset seats, national closed-list proportional representation and a 3.25% threshold. It identifies Ra’am with Mansour Abbas and records five seats in the prior 2022 election. The frozen criteria identify Ra’am as the United Arab List. The target is exactly six seats, with all seats of a qualifying joint or merged list counted under the supplied rules.', source_ids=[source['source_id']]),
        dict(text='The historical overview records the Central Elections Committee barring Ra’am and the Joint List on September 23, their Supreme Court appeal on September 29, and the Supreme Court overturning their disqualifications on October 2. The final cited report is dated October 2. Thus the earlier ban must not be treated as still in force at the October 11 forecast. These are pre-election eligibility developments, not the later election outcome or a win probability.', source_ids=[source['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source], claims, [outcome], '2026-10-27T00:00:00Z',
        'Exact condition, question and complete frozen criteria match the United Arab List/Ra’am exactly-six-seats target; joint-list/merger rules remain unchanged. Prior disqualification and its reversal are distinguished from the future seat result.',
        f'The exact contract is closed and UMA-resolved with terminal vector {market["outcomePrices"]}, matching the frozen provider label.',
        'Dated institutional and party background includes prior strength and the full ban/appeal/reversal sequence known before the forecast.',
        limits=LIMITS, context_level='historical_election_and_government_context', label_evidence_kind='native_platform_settlement')

def reservists_entry():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Reservists and New Economic Party win a seat' in r['question'])
    source, _ = historical('2026 Israeli legislative election', original['forecast_as_of_utc'])
    source['support_quotes'] = [SYSTEM, '| election_date = {{Start date|2026|10|27|df=y}}', '=== Submitted parties ===', '*[[The Reservists (political party)|The Reservists]] and the [[New Economic Party|Economic Party]]', 'The Zionist Home – The Reservists alliance split on 5 September, with [[Hili Tropper]] joining Yashar, while [[Yoaz Hendel]] allied with the [[New Economic Party]].']
    check_source(source, original['forecast_as_of_utc'])
    claims = [
        dict(text='The pinned pre-October-11 election overview schedules Israel’s legislative election for October 27, 2026. The Knesset has 120 seats allocated by national closed-list proportional representation, with a 3.25% threshold. Its submitted-party list explicitly includes the Reservists together with the Economic Party, linked there to the New Economic Party. A submitted list is not itself proof of crossing the threshold or winning seats.', source_ids=[source['source_id']]),
        dict(text='The same historical overview records the earlier Zionist Home–Reservists alliance splitting on September 5, with Hili Tropper joining Yashar and Yoaz Hendel allying with the New Economic Party. This distinguishes the named election list from an earlier alliance. The frozen target is the listed party winning at least one Knesset seat, rather than joining a cabinet, merely registering a list or the earlier alliance succeeding. No numerical forecast or final result is inferred from registration.', source_ids=[source['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source], claims, [outcome], '2026-10-27T00:00:00Z',
        'Exact native condition, question and complete frozen entry/threshold criteria match. The named Reservists–New Economic Party list is distinguished from the earlier Zionist Home alliance. No merger-counting rule is imported from other contracts.',
        f'The exact contract is closed and UMA-resolved with vector {market["outcomePrices"]}, agreeing with the provider label.',
        'Pre-forecast background supplies electoral threshold/system, submitted-list identity and the earlier alliance split. Commented-out infobox fields are not used as evidence.',
        limits=LIMITS+['No prior-seat count is taken from commented-out infobox fields.'], context_level='historical_election_and_government_context', label_evidence_kind='native_platform_settlement')

def yashar_plurality():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Will Yashar win the most seats' in r['question'])
    source, _ = historical('2026 Israeli legislative election', original['forecast_as_of_utc'])
    source['support_quotes'] = [SYSTEM, '| election_date = {{Start date|2026|10|27|df=y}}', '[[Gadi Eisenkot]] announced on 30 June 2025 that he would leave', '[[Yashar (political party)|Yashar]], which was formed on 16 September 2025.', "Eisenkot officially launched the party's campaign on 30 June 2026, centering his platform on government reform and the establishment of an inquiry commission into the 7 October attacks.", '* [[Yashar (political party)|Yashar]] and [[The Democrats (Israel)|The Democrats]] (10 September)', 'Two parties can sign a surplus-vote agreement that allows them to compete for leftover seats as if they were running together on the same list.']
    check_source(source, original['forecast_as_of_utc'])
    claims = [
        dict(text='The pre-September-13 historical overview schedules Israel’s legislative election for October 27, 2026 for 120 Knesset seats under national closed-list proportional representation with a 3.25% threshold. It describes Gadi Eisenkot leaving National Unity in June 2025, Yashar forming in September 2025 and Eisenkot launching its campaign in June 2026 with government reform and an October 7 inquiry commission as themes. These are historical party/campaign facts, not the later election result.', source_ids=[source['source_id']]),
        dict(text='The same dated version records Yashar and the Democrats signing a surplus-vote agreement on September 10 and explains that such agreements concern allocation of leftover seats. This is not treated as proof of a merged party or a joint candidate list. The contract asks which named list wins the largest number of Knesset seats, with vote/alphabetical tie-breaks and its explicit special treatment of Likud/Together, mergers and splits. A seat plurality is distinct from majority government or becoming prime minister.', source_ids=[source['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source], claims, [outcome], '2026-10-27T00:00:00Z',
        'Exact question, condition and full frozen rules match the Yashar seat-plurality target. Special Likud/Together precedence, other merger/split rules and tie-breaks are preserved; a surplus-vote deal is not automatically a merger.',
        f'The exact native contract is closed and UMA-resolved with vector {market["outcomePrices"]}, agreeing with the frozen label.',
        'Pre-forecast election/system, party formation, campaign and surplus-vote context support the target without later results.',
        limits=LIMITS, context_level='historical_election_and_government_context', label_evidence_kind='native_platform_settlement')

def dissolution_june():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if r['question'] == 'Israeli parliament dissolved by June 30?')
    source, _ = historical('2026 Israeli legislative election', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| election_date = By 27 October 2026', '| seats_for_election = All 120 seats in the [[Knesset]]', 'A new budget was passed on 30 March, avoiding early elections at that time.', 'Haredi factions push to dissolve Knesset, increasing likelihood of slightly earlier elections', 'date=12 May 2026', 'The government-backed dissolution bill passed its [[Reading (legislature)#Preliminary reading|preliminary reading]] on 20 May, by a vote of 110 in favor, with none opposed.', "The government's dissolution bill was passed in the [[House Committee (Israel)|House Committee]] on 1 June by a vote of nine in favor and none opposed.", 'Early the next morning, the Knesset passed the [[Reading (legislature)#First reading|first reading]] of the bill, with 106 votes in favor.']
    check_source(source, original['forecast_as_of_utc'])
    claims = [
        dict(text='The pinned pre-June-7 overview identifies the Knesset as a 120-seat legislature, with the next election scheduled by October 27, 2026. It records the March 30, 2026 budget passing and avoiding early elections at that point, followed by May pressure from Haredi factions for dissolution amid the conscription-law dispute. Those developments concern the sitting legislature before the forecast.', source_ids=[source['source_id']]),
        dict(text='The same historical version records the government-backed dissolution bill passing a preliminary reading on May 20 by 110 votes with none opposed, a House Committee stage on June 1 by nine votes with none opposed, and its first reading the next morning by 106 votes. Preliminary, committee and first-reading progress are not treated as completed dissolution. The target requires the sitting Knesset actually being dissolved within the frozen January 27–June 30 window, ending at 11:59 PM Eastern time; an election proposal or later election date alone does not satisfy it.', source_ids=[source['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source], claims, [outcome], '2026-07-01T04:00:00Z',
        'Exact condition, full question and frozen dissolution criteria match. The June 30 Eastern deadline is preserved and legislative bill stages are distinguished from effective dissolution.',
        f'The exact native contract is closed and UMA-resolved with vector {market["outcomePrices"]}, agreeing with the original provider label.',
        'Pre-forecast background gives the budget/conscription political context and the bill’s procedural progress through June 2 without treating it as the resolved event.',
        limits=['Historical secondary-source legislative chronology, not a complete news dossier or an independent official legal finding.', 'The overview has inconsistently labelled legislative-reading references; only explicitly stated stages are retained, not inferred passage into law.', 'Native No settlement is verified; no exhaustive independent proof of non-dissolution is claimed.', 'Original crowd observation time is retained.'], context_level='historical_election_and_government_context', label_evidence_kind='native_platform_settlement')

def block_bennett_rules():
    """Do not silently substitute Together for the frozen Bennett 2026 option."""
    import json
    from verify_diverse_elections import cached_fetch
    from verify_simple_forecasting_events import OUT, ROOT, fingerprint, digest
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key'] == 'kalshi:KXISRAELKNESSET-26-BEN')
    native = cached_fetch('https://api.elections.kalshi.com/trade-api/v2/markets/KXISRAELKNESSET-26-BEN', 'outcome')
    event = cached_fetch('https://api.elections.kalshi.com/trade-api/v2/events/KXISRAELKNESSET-26', 'contract_identity')
    metadata = json.loads((ROOT/event['payload_file']).read_bytes())['event']['product_metadata']['important_info']
    source, _ = historical('2026 Israeli legislative election', original['forecast_as_of_utc'])
    source['support_quotes'] = ['Together is a joint list between [[Bennett 2026]], headed by Bennett, and [[Yesh Atid]], headed by [[Yair Lapid]], with Bennett heading the combined list.', 'Later that month, Bennett 2026 and [[Yesh Atid]] announced their intention to contest the election jointly in an alliance named [[Together (Israel)|Together]].']
    check_source(source, original['forecast_as_of_utc'])
    path = OUT/'blocked_events_DO_NOT_PROMPT.json'
    records = json.loads(path.read_text())
    record = dict(event_key=original['event_key'], status='blocked_material_successor_party_rules_missing', reviewed_at='2026-11-22', input_sha256=fingerprint(original), criteria_sha256=digest(original['resolution_criteria'].encode()),
        native_evidence=native, additional_rule_evidence=event, background_sources=[source], native_important_info=metadata,
        reason='The frozen text names Bennett 2026, while pre-forecast background identifies its joint Together list with Yesh Atid. Separate native event-level important information says a party ceasing to contest separately resolves No and only its successor/survivor can resolve Yes. This material term is absent from the frozen input. The event metadata is retrieved now; its identifier is not independent proof of historical availability. Native finalized No alone does not establish whether the target was still uncertain at the forecast or how the option mapped to Together.',
        required_next_evidence='Obtain historically bound event-level terms and an unambiguous option/successor mapping as of the forecast; assess whether the standalone option was already ineligible before admitting or excluding. Do not relabel the option as Together or import Polymarket merger rules.')
    records = [r for r in records if r['event_key'] != original['event_key']] + [record]
    path.write_text(json.dumps(records, indent=2, ensure_ascii=False)+'\n')
    print('Blocked pending historical successor-party terms:', original['event_key'])

if __name__ == '__main__':
    import sys
    {'likud': likud_seats, 'otzma': otzma_seats, 'raam': raam_seats, 'reservists': reservists_entry, 'yashar': yashar_plurality, 'dissolution': dissolution_june, 'bennett-block': block_bennett_rules}[sys.argv[1]]()
