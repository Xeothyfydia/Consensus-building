"""Individual gubernatorial targets with pinned career and election-system context."""
from verify_diverse_elections import historical, exact_native
from verify_simple_forecasting_events import BASE, rows, check_source
from curate_simple_event_verification import admit

GOVERNORS = '[[2026 Brazilian gubernatorial elections|Elections for governors and vice governors]] of all 26 [[Federative units of Brazil|states]] and of the [[Federal District (Brazil)|Federal District]] are held on the same dates and with the same two-round system as the presidential election.'

def election_context(original):
    source, _ = historical('2026 Brazilian general election', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| election_date = 4 October 2026', 'If no candidate for president or governor receives the majority of the valid votes in the first round, a [[runoff election]] will be held on 25 October 2026.', GOVERNORS]
    check_source(source, original['forecast_as_of_utc'])
    return source

def daniel_vilela():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Daniel Vilela win the Governor' in r['question'])
    source, _ = historical('Daniel Vilela', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| name          = Daniel Vilela', '| office        = Governor of [[Goiás]]', '| term_start    = 31 March 2026', '| predecessor   = [[Ronaldo Caiado]]', '| office1       = Vice Governor of Goiás', '| term_start1   = 1 January 2023', '| term_end1     = 31 March 2026', '| party         = [[Brazilian Democratic Movement]] (since 2007)', 'From 2015 to 2019, he was a member of the [[Chamber of Deputies (Brazil)|Chamber of Deputies]].']
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned pre-September-13 biography identifies Daniel Vilela as a Brazilian Democratic Movement politician who succeeded Ronaldo Caiado as governor of Goiás on March 31, 2026, after serving as vice governor from January 2023. It also records federal Chamber of Deputies service from 2015 to 2019. His pre-election succession into office is background and does not itself satisfy the upcoming election-winner target.', source_ids=[source['source_id']]),
        dict(text='The pinned election overview schedules the first round for October 4, 2026 and, if no governor candidate receives a majority of valid votes, a runoff for October 25. It states that governor and vice-governor elections use the same two-round system and dates as the presidential contest. This Goiás contract concerns the winner of that election, excludes temporary/interim appointments, and preserves its June 2027 fallback; becoming governor earlier through succession is a different event.', source_ids=[system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'Exact condition, title and complete frozen rules match Daniel Vilela winning the Goiás gubernatorial election, including runoff and exclusion of pre-election temporary/interim appointments. Prior succession is not used to establish the label.',
        f'The exact election contract is closed and explicitly UMA-resolved with vector {market["outcomePrices"]}, agreeing with the original provider label.',
        'Dated career/party/succession facts plus election dates and two-round mechanics distinguish the relevant future vote from an already completed office transition.',
        limits=['Historical secondary-source career and election-system background, not a comprehensive state campaign/poll dossier.', 'Native platform settlement verified, not an independent official state vote-count audit.', 'The English state-election page was unavailable; a pinned biography and separate national election-system overview provide the reviewed context.', 'The original historical crowd probability and observation timestamp remain unchanged.'], context_level='historical_election_and_career_context', label_evidence_kind='native_platform_settlement')

def eder_mauro():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Éder Mauro win the Governor' in r['question'])
    source, _ = historical('Éder Mauro', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| name         = Éder Mauro', '| birth_name   = Éder Mauro Cardoso Barra', '| constituency = [[Pará]]', '| party        = [[Liberal Party (Brazil, 2006)|PL]] (since 2022)', "better known as '''Delegado Éder Mauro''' or simply '''Éder Mauro'''", 'having served as federal deputy representative since 2015.', 'Mauro ran for mayor of his hometown of [[Belém]] under the banner of the PSD party in 2016, but finished third with 128,549 votes (16.53% of the ballot)']
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned pre-September-13 biography identifies Éder Mauro Cardoso Barra, also known as Delegado Éder Mauro, as a politician representing Pará in the federal Chamber of Deputies since 2015 and affiliated with PL since 2022. It records his prior 2016 bid for mayor of Belém under PSD, where he finished third. That earlier municipal contest and former party affiliation are distinct from the upcoming Pará governor election; neither is treated as a current result or probability.', source_ids=[source['source_id']]),
        dict(text='The dated general-election overview schedules governor elections for October 4, 2026, with an October 25 runoff if no candidate receives a majority of valid votes. The supplied Pará contract resolves on the election winner, including any runoff, rather than federal-deputy reelection, a Belém mayoral result or a temporary appointment. Its official-results ambiguity rule and June 2027 fallback remain unchanged.', source_ids=[system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'Exact native condition, question and full frozen rules match Éder Mauro winning the Pará gubernatorial election, distinguished from prior Belém contests and legislative office.',
        f'The exact contract is closed and explicitly UMA-resolved with vector {market["outcomePrices"]}, matching the frozen provider label.',
        'Pinned identity, state/party/career and prior contest context plus dated governor election mechanics provide limited task-specific background.',
        limits=['Historical career and election-system context; no comprehensive 2026 state campaign or polling dossier is claimed.', 'The biography contains unrelated copy-editing/attribution defects in its old parliamentary-vote section; that section is excluded.', 'Native contract settlement verified, not an independent official vote-count audit.', 'Historical crowd-observation timestamps are retained.'], context_level='historical_election_and_career_context', label_evidence_kind='native_platform_settlement')

def hana_ghassan():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Hana Ghassan win the Governor' in r['question'])
    source, _ = historical('Hana Ghassan', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| name               = Hana Ghassan', '| party              = [[Brazilian Democratic Movement]]', '| term_start2        = 1 January 2023', '| term_end2          = 2 April 2026', 'She served as secretary of planning and administration of Pará from 2019 to 2022 and from January to August 2025.', "On April 2, 2026, following Barbalho's resignation to run for the Senate, she was sworn in as the new state governor."]
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned pre-September-27 biography identifies Hana Ghassan as an MDB politician who served as Pará vice governor from January 2023 to April 2026. Its infobox and career narrative record her succeeding Helder Barbalho as governor on April 2, 2026 after his resignation to run for the Senate. It also records prior state planning/administration responsibilities in 2019–2022 and January–August 2025. The older lead sentence still calling her vice governor is stale and is not used as her current-office status.', source_ids=[source['source_id']]),
        dict(text='The pinned general-election overview schedules governor elections for October 4, 2026, with a runoff on October 25 if no candidate receives a majority of valid votes. This contract concerns the elected winner in Pará. Ghassan’s earlier succession to office does not establish that she wins the later election; temporary/interim appointments are expressly excluded in the frozen criteria. The separate election result and June 2027 fallback remain the governing target.', source_ids=[system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'Exact condition, full question and complete frozen election-winner criteria match Hana Ghassan in Pará. Pre-election succession is distinguished from winning the election, and runoff/fallback rules are preserved.',
        f'The exact election contract is closed and explicitly UMA-resolved with terminal vector {market["outcomePrices"]}, agreeing with the frozen provider label. No label is inferred from her pre-election incumbency.',
        'Pinned career/party, administrative experience and succession context plus the election timetable/system establish limited task-specific background before the forecast.',
        limits=['Historical career/institutional context, not a complete state campaign or polling dossier.', 'The historical biography has a stale vice-governor lead; the concordant dated career narrative and infobox are used for the April succession.', 'Native settlement is verified, not an independent official vote-count audit.', 'Original crowd observation and forecast timestamps are preserved.'], context_level='historical_election_and_career_context', label_evidence_kind='native_platform_settlement')

def eduardo_paes():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Eduardo Paes win the Governor' in r['question'])
    source, _ = historical('Eduardo Paes', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| name                = Eduardo Paes', '| office              = [[List of mayors of Rio de Janeiro|Mayor of Rio de Janeiro]]', '| term_start          = 1 January 2021', '| term_end            = 20 March 2026', '| successor           = Eduardo Cavaliere', '| term_start2         = 1 January 2009', '| term_end2           = 1 January 2017', '| party               = [[Social Democratic Party (Brazil, 2011)|PSD]] (2021–present)']
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned pre-September-27 biography identifies Eduardo Paes as a PSD politician and former mayor of Rio de Janeiro city, serving in 2009–2017 and again from January 2021 to March 20, 2026, with Eduardo Cavaliere listed as successor. Those city-level offices are distinct from governor of Rio de Janeiro state, which is this contract’s target. No later gubernatorial result or numerical win estimate is inferred from his municipal career.', source_ids=[source['source_id']]),
        dict(text='The pinned general-election overview schedules state governor elections for October 4, 2026 and a potential October 25 runoff when no candidate wins a majority of valid votes. The frozen contract asks who wins the Rio de Janeiro gubernatorial election, including any runoff, and excludes temporary/interim appointments. It is not a question about the city mayoralty or who temporarily administers the state before the election.', source_ids=[system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'Exact native condition, title and complete frozen rules match Eduardo Paes winning the state governor election, distinguished from the Rio city mayoralty. Runoff and temporary-office exclusions remain intact.',
        f'The exact contract is closed and UMA-resolved with vector {market["outcomePrices"]}, agreeing with the original binary label.',
        'Dated party and municipal-career context plus the governor election timetable/system distinguish the politician, jurisdiction and future elected office.',
        limits=['Career and institutional context only; no complete 2026 nomination/campaign/poll dossier is claimed.', 'Native contract settlement verified, not an independent official state vote-count audit.', 'Original crowd probability and observation date are retained.'], context_level='historical_election_and_career_context', label_evidence_kind='native_platform_settlement')

def douglas_ruas():
    inputs = rows(BASE/'event_inputs.jsonl')
    original = next(r for r in inputs if 'Douglas Ruas win the Governor' in r['question'])
    assert original['resolution_criteria'] == next(r for r in inputs if 'Eduardo Paes win the Governor' in r['question'])['resolution_criteria']
    source, _ = historical('Douglas Ruas', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| name = Douglas Ruas', '| office  = President of the [[Legislative Assembly of Rio&nbsp;de&nbsp;Janeiro]]', '| term_start = 17 April 2026', '| party = [[Liberal Party (Brazil, 2006)|Liberal Party]] (since 2021)', 'He also served as secretary of cities of [[Rio de Janeiro (state)|Rio de Janeiro]] from 2023 to 2026 under Governor [[Cláudio Castro]].', 'He is the [[Liberal Party (Brazil, 2006)|Liberal Party]] candidate in the [[2026 Rio de Janeiro gubernatorial election|Rio de janeiro gubernatorial election]].']
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned pre-August-30 biography identifies Douglas Ruas as a PL politician, president of the Rio de Janeiro state Legislative Assembly since April 17, 2026, and formerly the state’s cities secretary under Cláudio Castro in 2023–2026. It identifies him as PL’s candidate for the 2026 governor election. Assembly leadership and a secretary appointment are distinct from winning that future gubernatorial vote.', source_ids=[source['source_id']]),
        dict(text='The pinned general-election overview sets October 4, 2026 for governor elections and October 25 for a runoff if no candidate wins a majority of valid votes. This Rio de Janeiro contract asks for the elected state governor, including a possible runoff; a temporary appointment or an earlier office is expressly insufficient. It does not ask who becomes mayor of Rio city or who leads the state legislature.', source_ids=[system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'Exact condition, question and complete frozen criteria match Douglas Ruas in the Rio de Janeiro gubernatorial election. The rules are identical to the separately reviewed Paes contract; legislative leadership is not substituted for the elected governorship.',
        f'The exact native contract is closed and UMA-resolved with terminal vector {market["outcomePrices"]}, agreeing with the original label.',
        'Pinned candidate/party and executive/legislative-career context plus dated election mechanics establish the named target before the forecast.',
        limits=['Historical career/candidate and institutional context rather than a complete campaign/poll dossier.', 'Native contract settlement verified, not an independent official vote-count audit.', 'The source differs by one day between an old secretary appointment field and its cited headline; no exact appointment day is claimed.', 'Original historical crowd probability and observation time remain unchanged.'], context_level='historical_election_and_career_context', label_evidence_kind='native_platform_settlement')

def ciro_gomes():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Ciro Gomes win the 2026 Ceará' in r['question'])
    source, _ = historical('Ciro Gomes', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| name = Ciro Gomes', '| office3 = [[Governor of Ceará]]', '| term_start3 = 15 March 1991', '| term_end3 = 6 September 1994', '| office4 = [[List of mayors of Fortaleza|Mayor of Fortaleza]]', '| term_start4 = 1 January 1989', '| term_end4 = 2 April 1990', '| office2 = [[Ministry of Finance (Brazil)|Minister of Finance]]', '| term_start2 = 6 September 1994', '| term_end2 = 31 December 1994', '| party = [[Brazilian Social Democracy Party|PSDB]] (since 2025)', 'Ciro Gomes joins PSDB, announces president of the party in CE (Ceará)', 'date=2025-10-17']
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned pre-August-16 biography identifies Ciro Gomes as a former Ceará governor (March 1991–September 1994), former Fortaleza mayor (1989–1990) and former federal finance minister (September–December 1994). It lists his PSDB affiliation since 2025 and cites an October 17, 2025 report of his joining that party. These are earlier offices and a pre-forecast party change, not the result of the forthcoming state election.', source_ids=[source['source_id']]),
        dict(text='The pinned general-election overview schedules governor elections for October 4, 2026 and an October 25 runoff if no candidate receives a majority of valid votes. The frozen Ceará contract asks whether Ciro wins that gubernatorial election, including any runoff, rather than a presidential race, a Fortaleza mayoral race or an appointed interim role. His past term as governor does not satisfy a question about a new election.', source_ids=[system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'Exact condition, question and full frozen criteria match Ciro Gomes winning the 2026 Ceará gubernatorial election. Earlier governorship, federal office and presidential races are distinguished from the specified state vote.',
        f'The exact native contract is closed and explicitly UMA-resolved with vector {market["outcomePrices"]}, matching the original provider label.',
        'Pinned state/city/federal career and dated party change, combined with the governor election timetable/system, establish limited pre-forecast context.',
        limits=['Historical career and institutional context, not a full 2026 state campaign/polling dossier.', 'No formal 2026 candidate-registration status is inferred from an older career biography.', 'Native market settlement verified, not an independent official state vote-count audit.', 'Original crowd probability and observation timestamp remain unchanged.'], context_level='historical_election_and_career_context', label_evidence_kind='native_platform_settlement')

def mateus_simoes():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Mateus Simões win the 2026 Minas' in r['question'])
    source, _ = historical('Mateus Simões', original['forecast_as_of_utc'])
    source['support_quotes'] = ['| name             = Mateus Simões', '| term_start2      = 1 January 2023', '| term_end2        = 22 March  2026', '| party            = [[Social Democratic Party (Brazil, 2011)|PSD]] (since 2025)', '| other_party      = [[New Party (Brazil)|NOVO]] (2016–2025)', 'From 2020 to 2022, he served as secretary general of Minas Gerais.', 'On March 22, 2026, he assumed the Governorship of Minas Gerais, replacing Romeu Zema.']
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned pre-September-13 biography identifies Mateus Simões as a PSD politician since 2025, previously affiliated with NOVO. It records service as Minas Gerais secretary general in 2020–2022 and vice governor from January 2023 to March 2026, followed by succession to Romeu Zema as governor on March 22, 2026. The older lead still describing him as vice governor is stale and is not used as his current office.', source_ids=[source['source_id']]),
        dict(text='The pinned election-system overview schedules governor elections for October 4, 2026 and, if no candidate wins a majority of valid votes, an October 25 runoff. The frozen contract asks whether Simões wins that Minas Gerais election, including any runoff. His March succession is not itself an election victory; pre-election temporary/interim appointments are excluded by the contract. No previous ticket vote share is substituted for his probability of winning this contest.', source_ids=[system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'The exact native condition, question and full frozen rules match Mateus Simões winning the Minas Gerais gubernatorial election. Previous vice-governorship and succession are distinguished from the later elected winner.',
        f'The exact contract is closed and UMA-resolved with vector {market["outcomePrices"]}, agreeing with the original provider label.',
        'Pinned party/career/succession context plus election dates and two-round mechanics identify the target before the forecast while omitting stale current-office wording.',
        limits=['Historical career/institutional context, not a full state campaign or polling dossier.', 'The biography has a stale vice-governor lead; its concordant infobox and dated succession sentence are used instead.', 'Native contract settlement verified, not an independently audited official vote count.', 'Original historical crowd probability and observation time remain unchanged.'], context_level='historical_election_and_career_context', label_evidence_kind='native_platform_settlement')

def gabriel_azevedo():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if 'Gabriel Azevedo win the 2026 Minas' in r['question'])
    source, _ = historical('Eleições estaduais em Minas Gerais em 2026', original['forecast_as_of_utc'], language='pt')
    source['support_quotes'] = ['|eleição_data=4 de outubro de 2026<br>(Primeiro turno)', "|'''Gabriel Azevedo<br>'''<small>Gabriel Sousa Marques de Azevedo</small>", "|'''[[Movimento Democrático Brasileiro (1980)|MDB]]'''", '* [[Câmara Municipal de Belo Horizonte|Vereador <small>de Belo Horizonte</small>]] <small>(2017–2024);</small>', '* Presidente <small>da Câmara Municipal de Belo Horizonte</small> <small>(2023–2024).</small>', 'MDB lança Gabriel Azevedo como candidato ao governo de Minas Gerais', '|data=2026-08-01']
    check_source(source, original['forecast_as_of_utc'])
    system = election_context(original)
    claims = [
        dict(text='The pinned Portuguese-language state-election overview, published before the August 30 forecast, identifies Gabriel Azevedo as Gabriel Sousa Marques de Azevedo, an MDB candidate for Minas Gerais governor. Its candidate table records his Belo Horizonte council service in 2017–2024 and council presidency in 2023–2024, and cites an August 1, 2026 report of MDB launching his candidacy. This is the politician, not the actor Gabriel Azevedo de Souza who shares his short name. The English summary translates only the quoted historical source facts.', source_ids=[source['source_id']]),
        dict(text='The state overview schedules the first round for October 4, 2026. The separately pinned national overview explains the potential October 25 governor runoff if no candidate wins a majority of valid votes. This contract asks whether Gabriel wins the state governorship, including any runoff, rather than winning a city council seat, leading the council or becoming mayor of Belo Horizonte. Its exclusion of temporary appointments and June 2027 fallback remain intact.', source_ids=[source['source_id'], system['source_id']]),
    ]
    outcome, market = exact_native(original)
    return admit(original['event_key'], [source, system], claims, [outcome], '2026-10-04T00:00:00Z',
        'Exact native condition, question and full frozen criteria match Gabriel Azevedo in the Minas Gerais gubernatorial election. The Portuguese candidate table binds his full name, party and prior office, excluding the actor namesake.',
        f'The exact contract is closed and explicitly UMA-resolved with vector {market["outcomePrices"]}, agreeing with the original provider label.',
        'Pinned Portuguese candidate and August nomination context plus a separate election-system overview establish identity, candidacy, date and target before the forecast.',
        limits=['Translated pinned secondary-source candidate/career and institutional context, not an exhaustive campaign or polling dossier.', 'The actor namesake source was inspected and rejected as irrelevant; it is not included in the input.', 'No present-day template rendering or later state-election result is used for background.', 'Native contract settlement verified, not an independent official vote-count audit.'], context_level='historical_candidate_and_election_context', label_evidence_kind='native_platform_settlement')

def block_cleitinho_inauguration():
    import json
    from verify_diverse_elections import cached_fetch
    from curate_simple_event_verification import acquired
    from verify_simple_forecasting_events import ROOT, OUT, normalize, fingerprint, digest
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='kalshi:KXMINASGOV-26OCT04-CAZE')
    url='https://api.elections.kalshi.com/trade-api/v2/markets/KXMINASGOV-26OCT04-CAZE'
    response=cached_fetch(url,'outcome');market=json.loads((ROOT/response['payload_file']).read_bytes())['market']
    assert normalize(original['resolution_criteria']).startswith(normalize(market['rules_primary']+' '+market['rules_secondary']))
    native=acquired(url,['KXMINASGOV-26OCT04-CAZE','2026-10-05T15:41:37.117866Z','is inaugurated/sworn in/takes office','the scheduled inauguration date passes without a different candidate taking office'])
    check_source(native)
    event=cached_fetch('https://api.elections.kalshi.com/trade-api/v2/events/KXMINASGOV-26OCT04','contract_rules_review')
    context,_=historical('Eleições estaduais em Minas Gerais em 2026',original['forecast_as_of_utc'],language='pt')
    context['support_quotes']=['entre 6 de janeiro de 2027 até 6 de janeiro de 2031.', "|'''[[Cleitinho|Cleitinho Azevedo]]'''<br><small>Cleiton Gontijo de Azevedo</small>"]
    check_source(context,original['forecast_as_of_utc'])
    path=OUT/'blocked_events_DO_NOT_PROMPT.json';records=json.loads(path.read_text())
    record=dict(event_key=original['event_key'],status='blocked_inauguration_requirement_unverified',reviewed_at='2026-11-22',input_sha256=fingerprint(original),criteria_sha256=digest(original['resolution_criteria'].encode()),native_evidence=native,event_metadata_evidence=event,background_sources=[context],
        reason='Native settlement is Yes on October 5, but the matching frozen/native direct-election rules require winning plus taking office or the scheduled inauguration date passing without another candidate taking office. The pre-forecast state overview gives January 6, 2027 as the term start, still future at this review. No qualifying early inauguration or historically applicable accelerated-determination exception has been verified; the current native event metadata supplies none. The native settlement alone does not reconcile that additional condition.',
        required_next_evidence='Verify a qualifying taking-office event or historically applicable accelerated-settlement terms; otherwise keep pending until the original inauguration condition can be evaluated. Do not silently simplify this Kalshi contract to the Polymarket election-winner criterion or treat October certification as inauguration.')
    records=[r for r in records if r['event_key']!=original['event_key']]+[record]
    path.write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n')
    print('Blocked unresolved inauguration condition:',original['event_key'])

if __name__ == '__main__':
    import sys
    {'goias': daniel_vilela, 'eder': eder_mauro, 'hana': hana_ghassan, 'paes': eduardo_paes, 'ruas': douglas_ruas, 'ciro': ciro_gomes, 'mateus': mateus_simoes, 'gabriel': gabriel_azevedo, 'cleitinho-block': block_cleitinho_inauguration}[sys.argv[1]]()
