"""Review a threshold label without hiding disagreement in reported vote shares."""
from verify_diverse_elections import historical, cached_fetch
from curate_simple_event_verification import acquired, admit
from verify_simple_forecasting_events import BASE, rows, check_source

def verify():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key'] == 'metaculus:43844')
    background, _ = historical('2026 Zambian general election', original['forecast_as_of_utc'])
    background['support_quotes'] = ['| election_date = 13 August 2026', '| candidate1 = [[Hakainde Hichilema]]', '| party1 = United Party for National Development', '| running_mate1 = [[Mutale Nalumango]]', '| candidate2 = [[Brian Mundubile]]', '| party2 = National Reconciliation Party for Unity and Prosperity', '| alliance2 = [[Tonse Alliance]]', 'The [[President of Zambia|president]] is elected via the [[two-round system]].']
    check_source(background, original['forecast_as_of_utc'])
    bbc = 'https://www.bbc.com/pidgin/articles/czrjzexnl17o'
    aj = 'https://www.aljazeera.com/news/2026/8/18/zambias-hichilema-wins-second-term-as-president'
    cached_fetch(bbc, 'credible_outcome_corroboration')
    cached_fetch(aj, 'credible_outcome')
    one = acquired(bbc, ['18 August 2026', 'Di Zambia Electoral Commission announce di final results from all di 226 constituencies', '2,965,326 votes', 'dat na 60.49 percent of di votes.', '4,902,050'])
    two = acquired(aj, ['Published On 18 Aug 2026', 'Hichilema received roughly 61.4 percent of valid votes'])
    for source in [one, two]:
        check_source(source)
    assert 60.49 < 65 and 61.4 < 65 and 2965326 / 4902050 < .65
    claims = [
        dict(text='The pinned pre-August-2 overview schedules Zambia’s general election for August 13, 2026. It identifies incumbent Hakainde Hichilema of UPND with running mate Mutale Nalumango, and challenger Brian Mundubile of the National Reconciliation Party for Unity and Prosperity within the Tonse Alliance. It describes the presidential contest as using a two-round system. These are pre-vote identities and election mechanics, not results.', source_ids=[background['source_id']]),
        dict(text='The frozen question asks whether Hichilema receives at least 65% of the first-round presidential votes. Winning the presidency, avoiding a runoff, parliamentary seat share and turnout are different quantities. A victory below 65% would still resolve this question No. The original stored Metaculus community probability is retained as a probability of crossing that threshold, not a projected vote share.', source_ids=[background['source_id']]),
    ]
    return admit(original['event_key'], [background], claims, [one, two], '2026-08-13T00:00:00Z',
        'The original criterion accepts official results or credible sources and concerns at least 65% in the first round. The BBC and AFP/Reuters report carried by Al Jazeera both describe the August 2026 presidential result and put Hichilema below that threshold, despite disagreeing on the exact percentage.',
        'BBC reports final commission results as 2,965,326 votes out of 4,902,050 valid votes (60.49%); Al Jazeera reports roughly 61.4% of valid votes. Both independently retrieved reports support No at 65%. The numerical disagreement is retained and is not reconciled by inventing a preferred exact count. This review supports the binary threshold label only, not an independently audited precise vote share.',
        'A pinned pre-forecast revision supplies the election date, candidate/party/coalition identities, running mate and two-round mechanism. The threshold, win, vote-share and turnout quantities are distinguished explicitly.',
        limits=['Exact vote shares differ between the reviewed news reports; only their common below-65% implication is admitted.', 'The reporting grade is credible_reporting, not primary official count or native Metaculus API verification. The public Metaculus post API returned HTTP 403 and was not bypassed.', 'Historical institutional/candidate context, not a full campaign or polling dossier.', 'Outcome articles are retrieved now and used only for labels, never as pre-forecast background.'], context_level='historical_election_and_candidate_context', label_evidence_kind='credible_reporting')

if __name__ == '__main__':
    verify()
