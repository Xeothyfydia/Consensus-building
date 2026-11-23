"""Verify selected public-affairs contracts with pinned pre-forecast context."""
import argparse

from verify_diverse_elections import reviewed_election

CASES = {
    'senate-cross-state': (
        'Reps lose Senate Seat in any Trump+10 State and win in a Kamala State', '2026 United States Senate elections',
        ['Five incumbent Democratic senators represent states won by [[Kamala Harris]] by single-digit margins in 2024',
         'Democrats are defending 13 seats and Republicans 22'],
        ['The pinned Senate overview identifies five Democratic incumbents in states Harris won by single digits in 2024 and reports that Democrats were defending 13 seats and Republicans 22. The market requires both a Republican Senate win in a Harris-won state and a Republican Senate loss in a state Trump won by at least ten percentage points.'],
        '2026-11-03T00:00:00Z',
        'The exact native and frozen rules require both conditions, with state classifications based on the 2024 presidential results.',
        ['The binary settlement does not identify which condition failed.'],
    ),

    'yemen-june': (
        'Israel strike on Yemen by June 30', 'Israeli attack on Yemen',
        ['[[20 July 2024 Israeli attack on Yemen]]', '[[May 2025 Israeli attacks on Yemen]]',
         '[[September 2025 Israeli attacks in Yemen]]'],
        ['The pinned historical index lists earlier Israeli strikes in Yemen in July 2024 and May and September 2025. Those incidents provide historical context for the separate 2026 forecast.'],
        '2026-06-30T21:00:00Z',
        'The native and frozen rules match the June 30 Israeli local-time deadline and specify the kind of incident that would qualify.',
        ['The background establishes earlier incidents only. The outcome evidence is the exact native market settlement.'],
    ),

    'us-iran-november-ceasefire': (
        'US x Iran ceasefire continues through November 15', 'Islamabad Memorandum',
        ['The memorandum was a 14-point "framework agreement"',
         'The United States and Iran reached a final agreed-upon text for a peace deal to end the war on 12 June 2026'],
        ['The pinned chronology describes the June U.S.–Iran Islamabad Memorandum as a 14-point framework agreement. The October forecast asks whether the ceasefire continues through November 15 under the market’s specific definition.'],
        '2026-11-02T00:00:00Z',
        'The exact original rules define the No outcome by a qualifying U.S. action against Iran before the November 15 local deadline. Contemporary reporting places the event associated with the native No settlement on November 2. The date is conservatively recorded at the start of that day.',
    ),

    'iran-nuclear-agreement': (
        'US-Iran nuclear deal before 2027', 'Islamabad Talks',
        ['Talks failed to reach an agreement', '[[Nuclear program of Iran|Iranian nuclear program]]',
         'The talks concluded on 12 April 2026'],
        ['The pinned overview records that the April 2026 U.S.–Iran talks in Islamabad ended without an agreement and identifies Iran’s nuclear program as a point of disagreement. The market asks whether a publicly announced mutual agreement covering nuclear research or weapons development is reached by year-end.'],
        '2026-06-14T00:00:00Z',
        'The original criteria require a publicly announced mutual agreement on the specified subject regardless of when it takes effect. The separately reviewed June Islamabad Memorandum text contains a nuclear-weapons commitment, consistent with the native Yes settlement.',
        ['The June memorandum was a framework agreement. The native settlement is the label evidence.'],
    ),

    'schumer-next-leader': (
        'Chuck Schumer be the next US Senate Minority Leader', 'Chuck Schumer',
        ['| office1 = [[Party leaders of the United States Senate|Senate Minority Leader]]',
         '| term_start1 = January 3, 2025', '| state = [[New York (state)|New York]]'],
        ['The pinned biography identifies Chuck Schumer as a U.S. senator from New York and records that his Senate minority leadership term began in January 2025. The market asks who is chosen as the first minority leader of the next Congress after the November 3 election.'],
        '2026-11-03T00:00:00Z',
        'The exact original contract concerns selection for the incoming Congress and retains its June 2027 fallback.'),

    'ukraine-framework': (
        'Ukraine officially agrees to a US backed ceasefire framework', 'Peace negotiations in the Russo-Ukrainian war (2022–present)',
        ['On 11 March, U.S. and Ukrainian officials met in [[Jeddah]], Saudi Arabia.',
         'Ukraine accepted the U.S. plan for a 30-day ceasefire'],
        ['The pinned chronology records the March 2025 U.S.–Ukraine meeting in Jeddah and Ukraine’s acceptance of a U.S. proposal for a 30-day ceasefire. The market asks about formal Ukrainian acceptance of a U.S.-endorsed framework intended to end the war.'],
        '2026-07-01T04:00:00Z',
        'The original rules specify the qualifying written instruments, published government announcements, or formal Ukrainian government actions and the June 30 Eastern-time deadline.'),

    'israel-iran-peace': (
        'Israel x Iran permanent peace deal by July 31', '2026 Iran war ceasefire',
        ['United States and Iran agreed on temporary ceasefire for two weeks',
         'new ceasefire conditions for a period of 60 days were agreed'],
        ['The pinned pre-forecast overview describes a temporary April U.S.–Iran ceasefire and subsequent 60-day ceasefire terms. The frozen market requires a permanent end to hostilities agreed between Israel and Iran.'],
        '2026-08-01T04:00:00Z',
        'The exact native rules cover a permanent Israel–Iran agreement by July 31 Eastern time and exclude temporary arrangements.'),
    'russia-ukraine-ceasefire': (
        'Russia x Ukraine ceasefire agreement by October 31', 'Peace negotiations in the Russo-Ukrainian war',
        ['Peace negotiations in the [[Russo-Ukrainian war]] have been ongoing since the war began in 2014',
         'Between 2014 and 2022 there were 29 [[ceasefire]]s'],
        ['The pinned overview describes negotiations dating back to 2014 and records earlier ceasefires between 2014 and 2022. The frozen rules ask for a mutually agreed suspension of direct engagement in the applicable 2026 window.'],
        '2026-11-01T04:00:00Z',
        'The exact native rules require a qualifying mutually agreed suspension by October 31 Eastern time.'),

    'combined-seats': (
        'Republicans hold 47–49 Senate seats and 193–207 House seats', '2026 United States Senate elections',
        ['| election_date = November 3, 2026',
         '33 Class 2 seats, as well as 2 Class 3 seats being determined in special elections'],
        ['The pinned overview schedules the November 3 Senate elections and lists 33 regular races plus two special elections. The frozen contract requires the Republican seat totals in both chambers to fall within their respective ranges after the midterms.'],
        '2026-11-03T00:00:00Z',
        'The original rules and exact native question cover the joint Republican ranges of 47–49 Senate seats and 193–207 House seats.'),

    'senate-51': (
        'Republican Party hold exactly 51 Senate seats', '2026 United States Senate elections',
        ['| election_date = November 3, 2026',
         '33 Class 2 seats, as well as 2 Class 3 seats being determined in special elections'],
        ['The pre-forecast overview schedules the Senate elections for November 3 and identifies 33 regular races and two special elections. The frozen contract asks whether Republicans reach exactly 51 seats across the resulting Senate, including seats already held.'],
        '2026-11-03T00:00:00Z',
        'The original market rules specify attribution of seats after the election and the exact target is 51 seats.'),

    'arizona-seats': (
        'Democrats win exactly 5 House seats in Arizona', '2026 United States House of Representatives elections in Arizona',
        ['All 9 Arizona seats to the [[United States House of Representatives]]', '| election_date = November 3, 2026'],
        ['The pinned overview schedules Arizona’s nine regular U.S. House races for November 3. The frozen contract counts Democratic wins for the incoming Congress across those races and excludes special elections for the remainder of an existing term.'],
        '2026-11-03T00:00:00Z',
        'The exact native question and frozen seat-attribution rules cover five Democratic House seats in Arizona.'),
    'blockade': (
        'US announces end of Iranian blockade by October 31', '2026 United States naval blockade of Iran',
        ['On 13&nbsp;July, Trump announced that the US will reinstate the blockade.',
         'On 14&nbsp;June, Trump and Iran announced that they had reached [[Islamabad Memorandum|an agreement]]'],
        ['The pinned overview records the June Islamabad Memorandum announcement and the July 13 announcement reinstating the U.S. naval blockade. The frozen contract asks about a subsequent official U.S. announcement of general termination or suspension within its window.'],
        '2026-11-01T04:00:00Z',
        'The exact frozen rules distinguish an official termination or suspension announcement from an exemption or a conditional statement.'),

    'midterms-date': (
        '2026 Midterm Elections happen as scheduled', '2026 United States elections',
        ['are scheduled to be held, in large part, on November 3, 2026',
         '[[United States midterm election|midterm elections]]'],
        ['The pinned May overview schedules the U.S. midterm elections for November 3, 2026. The frozen contract asks whether they occur on that date.'],
        '2026-11-03T00:00:00Z',
        'The exact question and frozen criteria specify November 3, 2026 as the election date.'),

    'cornyn': (
        'John Cornyn win the Texas Republican Senate Primary runoff', '2026 United States Senate election in Texas',
        ['Incumbent senator [[John Cornyn]] is seeking a fifth term',
         'which is progressing to a runoff after no candidate reached a majority in the first round'],
        ['The pinned overview identifies incumbent John Cornyn and Texas Attorney General Ken Paxton as the Republican runoff contenders after no candidate won a first-round majority. The original rules schedule the runoff for May 26 and base the margin on valid votes.'],
        '2026-05-26T00:00:00Z',
        'The exact question and frozen market rules cover a Cornyn victory by at least nine percentage points in the runoff. The native settlement supplies the binary label.'),
    'denton': (
        'Democrats win Denton County', '2024 United States Senate election in Texas',
        ['[[Denton County, Texas|Denton]]\n| {{party shading/Republican}} |237,978\n| {{party shading/Republican}} |53.07%\n| {{party shading/Democratic}} |200,676\n| {{party shading/Democratic}} |44.75%'],
        ['The pinned historical results table records that in the 2024 U.S. Senate election, the Republican candidate received 53.07% and the Democratic candidate 44.75% in Denton County. The frozen contract covers the separate November 3, 2026 county-level result.'],
        '2026-11-03T00:00:00Z',
        'The exact market ranks candidates by valid votes in Denton County and applies its surname tie-break and nominee-replacement provisions.'),

    'progressistas': (
        'Progressistas (PP) hold the most seats', '2026 Brazilian general election',
        ['54 of the 81 seats in the [[Federal Senate (Brazil)|Federal Senate]]',
         '| party5 = Progressistas', '| election_date = 4 October 2026'],
        ['The pinned election overview schedules the October 4 vote, names Progressistas, and records that 54 of the Federal Senate’s 81 seats are contested. The contract ranks parties across the whole chamber, including seats outside the 2026 election.'],
        '2026-10-04T00:00:00Z',
        'The frozen rules rank parties by total Senate seats and use listed party abbreviations to break ties.'),
    'vance': (
        'JD Vance have a diplomatic meeting with Iran', 'JD Vance',
        ['Vance was the head of the U.S. delegation at the [[Islamabad Talks|April 2026 negotiations with Iran in Islamabad]]'],
        ['The pinned biography identifies JD Vance as the head of the U.S. delegation to the April 2026 negotiations with Iran in Islamabad. Those talks predate the market opening and provide background for the forecast about a later qualifying meeting.'],
        '2026-06-21T17:49:47Z',
        'The original rules require Vance to be physically present and actively negotiate on behalf of the United States. They allow authorized mediation. The June 21 timestamp is the recorded native close.'),

    'pahlavi': (
        'Reza Pahlavi enter Iran', 'Reza Pahlavi',
        ['the former [[Crown prince|Crown Prince]] of the [[Pahlavi dynasty]] of Iran',
         'he moved to the United States to undergo pilot training',
         "Iran's exiled crown prince rises as a figure in protests, decades after leaving his homeland"],
        ['The pinned biography identifies Reza Pahlavi as Iran’s former crown prince, records that he left for pilot training in the United States in 1978, and cites January 2026 reporting on his role in Iranian opposition politics from exile.'],
        '2026-06-01T04:00:00Z',
        'The exact frozen rules require physical entry onto Iranian land before the May 31 Eastern-time deadline. Airspace and maritime entry do not qualify.'),
    'marcal': (
        'Pablo Marçal finish in third place', '2026 Brazilian general election',
        ['On 21 February 2025, Marçal was declared ineligible until 2032',
         "On 20 August 2026, Brazil's [[Superior Electoral Court]] unanimously ruled to bar Marçal from participating in debates",
         'The court also barred him from carrying out campaign activities'],
        ['The pinned pre-forecast overview reports earlier electoral eligibility rulings involving Pablo Marçal and an August 20 Superior Electoral Court order restricting debates and campaign activities. These legal and campaigning constraints were public before the forecast.'],
        '2026-10-04T00:00:00Z',
        'The exact frozen rules rank the candidates by valid votes in the first round and use an alphabetical surname tie-break. The target is third place.'),
}

for month_day, deadline in (
    ('September 30', '2026-09-30T20:30:00Z'),
    ('October 31', '2026-10-31T20:30:00Z'),
):
    CASES[f'israel-iran-{month_day.split()[0].lower()}'] = (
        f'Israel x Iran ceasefire continues through {month_day}', '2026 Iran war ceasefire',
        ['new ceasefire conditions were agreed upon on 12 June',
         'United States and Iran agreed on temporary ceasefire for two weeks'],
        ['The pre-forecast overview describes the temporary U.S.–Iran ceasefire in April and renewed terms in June. The market sets its own criterion for continuation of a ceasefire between Israel and Iran.'],
        deadline,
        f'The exact market rules define continuation through {month_day} at 11:59 p.m. Iran Standard Time and specify what interrupts it.',
    )

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('event', choices=CASES)
    reviewed_election(*CASES[parser.parse_args().event])
