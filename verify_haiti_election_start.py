"""Verify a missed voting-start deadline without leaking a later page rename."""
from verify_diverse_elections import historical, cached_fetch
from curate_simple_event_verification import acquired, admit
from verify_simple_forecasting_events import BASE, rows, check_source

def verify():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key'] == 'metaculus:43496')
    # The page's history moved to a later title. Only the old revision's facts
    # and oldid URL enter the input; its current title stays in the audit.
    background, _ = historical('2027 Haitian general election', original['forecast_as_of_utc'])
    background['support_quotes'] = ['General elections are scheduled to be held in [[Haiti]] in 2026.', 'The most recent Haitian elections were held in 2015 and 2016', 'After the mandate of the Transitional Presidential Council expired on 7 February 2026', 'support acting prime minister [[Alix Didier Fils-Aimé]] as the sole executive of Haiti until elections are held.', 'the first round of voting to be held on 30 August 2026', 'However, it was delayed after the government paused the electoral process after rejecting the budget requested by the electoral council.', 'the first round may be delayed until December 2026.', 'Haiti election decree sparks backlash over 30,000-member rule', 'date=12 May 2026']
    check_source(background, original['forecast_as_of_utc'])
    news = 'https://haitiantimes.com/2026/10/29/haiti-postpones-elections-july-2027-decade-without-vote/'
    official = 'https://cephaiti.ht/publication-du-calendrier-electoral-actualise/'
    cached_fetch(news, 'credible_outcome')
    cached_fetch(official, 'official_outcome_corroboration')
    one = acquired(news, ['Oct. 29, 2026', 'first round of elections to July 18, 2027', 'elections that have not been held in more than a decade.'])
    two = acquired(official, ['PUBLICATION DU CALENDRIER ÉLECTORAL ACTUALISÉ', 'Ce calendrier résulte de la promulgation du Décret électoral du 6 octobre 2026', 'la poursuite des opérations électorales', 'en vue de l’organisation d’élections inclusives, crédibles et transparente', 'Pétion-ville, le 28 octobre 2026'])
    for source in [one, two]:
        check_source(source)
    claims = [
        dict(text='The pinned pre-June-7 overview describes Haiti’s last elections as occurring in 2015–2016 and the next general elections as planned for 2026. It records the Transitional Presidential Council’s mandate ending on February 7, 2026 and support for acting prime minister Alix Didier Fils-Aimé to lead the executive until elections are held. These are historical transition facts, not a later election outcome.', source_ids=[background['source_id']]),
        dict(text='The same historical revision records an earlier timetable targeting August 30 for first-round voting, but also a May 12 report that the process had been paused after rejection of the electoral council’s requested budget and that the first round might be delayed to December. The earlier August date is therefore a plan with known delays, not a guaranteed polling day. The target requires official popular presidential voting actually to begin before September 1; party registration, candidate registration, a decree or a calendar announcement does not itself qualify.', source_ids=[background['source_id']]),
    ]
    return admit(original['event_key'], [background], claims, [one, two], '2026-09-01T00:00:00Z',
        'The frozen criterion accepts credible sources and asks whether official popular presidential voting begins before September 1, 2026. The October retrospective explicitly says the August 30 first-round date was scrapped and that elections had still not been held; the electoral council’s October 28 note corroborates continuing preparations and a revised calendar.',
        'The Haitian Times October 29 report says first-round voting was postponed to July 18, 2027 after August 30 and December 13 plans were scrapped, explicitly describing no elections for over a decade. The CEP October 28 press note confirms a revised calendar following the October 6 decree and ongoing preparations to organize elections. Together they support the original No label for voting beginning before September 1; a plan or registration activity is not counted as voting.',
        'Pinned historical transition and budget-delay context captures both the original August plan and the pre-forecast reason it could slip. The later renamed page title and all later election-calendar facts are confined to the audit/outcome evidence.',
        limits=['Credible retrospective reporting corroborated by an official process/calendar note; not native Metaculus API verification or an observation of every polling location.', 'The current Wikipedia title contains a later year; only pre-forecast revision text and an oldid URL are exported, never that current title.', 'The retrieved official calendar PDF is image-only under text extraction and is not claimed as verified numerical/date evidence; the reviewed official HTML note and retrospective article are used.', 'No later calendar or outcome source is included in the model input.', 'September 1 UTC is a conservative forecast exclusion bound; the June forecast is well before the deadline.'], context_level='historical_electoral_transition_and_delay_context', label_evidence_kind='credible_reporting')

if __name__ == '__main__':
    verify()
