"""Review Senate nomination contracts against dated election overviews."""
from verify_diverse_elections import reviewed_election


def verify(name, state, party, title, day, date_quote, quotes, context):
    return reviewed_election(
        f'{name} be the {party} nominee for Senate in {state}', title,
        [date_quote, *quotes],
        [context, f'The contract uses the winner of the {party} Senate primary in {state} and specifies Other if the primary does not take place. The primary determines the nomination for the later general election.'],
        f'{day}T00:00:00Z',
        f'The exact native condition and frozen rules identify {name} in the {party} Senate nomination contest in {state}.',
    )


if __name__ == '__main__':
    import sys
    cases = {
        'turek': ('Josh Turek', 'Iowa', 'Democratic', '2026 United States Senate election in Iowa',
                  '2026-06-02', 'will be held on June 2, 2026',
                  ['[[Joni Ernst]] declined to seek re-election to a third term',
                   "[[Josh Turek]], [[Iowa House of Representatives|state representative]] from the [[Iowa's 20th House of Representatives district|20th district]] (2023–present)"],
                  'The dated Iowa overview identifies Josh Turek as the state representative for District 20 since 2023 and lists him in the Democratic field. Incumbent Joni Ernst declined to seek another term. The primary was scheduled for June 2.'),
        'dooley': ('Derek Dooley', 'Georgia', 'Republican', '2026 United States Senate election in Georgia',
                   '2026-05-19', 'will be held on May 19, 2026, with runoff elections on June 16, 2026',
                   ['[[Derek Dooley (American football)|Derek Dooley]], former [[Tennessee Volunteers football]] head coach',
                    'Former college football coach Derek Dooley enters Georgia Senate race'],
                   'The dated Georgia overview lists former Tennessee football coach Derek Dooley in the Republican field. It schedules the primary for May 19 and a June 16 runoff if no candidate receives a majority.'),
        'mizusawa': ('Bert Mizusawa', 'Virginia', 'Republican', '2026 United States Senate election in Virginia',
                     '2026-08-04', 'will be held on August 4, 2026',
                     ['[[Bert Mizusawa]], retired [[United States Army]] [[Major general (United States)|major general]], candidate for U.S. Senate in [[2018 United States Senate election in Virginia|2018]]',
                      '[[Mark Warner]] is running for re-election to a fourth term'],
                     'The dated Virginia overview lists retired Army major general Bert Mizusawa, a former 2018 Senate candidate, in the Republican field. Democratic incumbent Mark Warner was seeking a fourth term. The primary was scheduled for August 4.'),
        'coons': ('Chris Coons', 'Delaware', 'Democratic', '2026 United States Senate election in Delaware',
                  '2026-09-15', 'will take place on September 15, 2026',
                  ['[[Chris Coons]] is seeking a third full term', 'incumbent U.S. senator (2010–present)'],
                  'The dated Delaware overview lists Chris Coons as the sitting Democratic senator since 2010 and says he was seeking a third full term. It schedules the primary for September 15.'),
        'pappas': ('Chris Pappas', 'New Hampshire', 'Democratic', '2026 United States Senate election in New Hampshire',
                   '2026-09-08', 'will be held on September 8, 2026',
                   ['[[Jeanne Shaheen]] declined to seek re-election to a fourth term',
                    '[[Chris Pappas (American politician)|Chris Pappas]], [[U.S. representative]] for {{ushr|NH|1}} (2019–present)',
                    'Progressive Manzur To Challenge Pappas in Dem Senate Primary'],
                   'The dated overview records Jeanne Shaheen’s decision to retire, lists first-district US representative Chris Pappas in the Democratic field, and cites Karishma Manzur’s challenge. It schedules the primary for September 8.'),
        'shulli': ('John Shulli', 'Delaware', 'Republican', '2026 United States Senate election in Delaware',
                   '2026-09-15', 'will take place on September 15, 2026',
                   ['*John Shulli, instructor at the [[U.S. Army War College]]',
                    'John Shulli, U.S. Senate'],
                   'The dated Delaware overview lists John Shulli, an instructor at the US Army War College, among the Republican Senate contenders and schedules the primary for September 15.'),
        'moody': ('Ashley B. Moody', 'Florida', 'Republican', '2026 United States Senate special election in Florida',
                  '2026-08-18', 'will be held August 18, 2026',
                  ['to finish the last two years of former', '[[Ashley Moody]], incumbent U.S. senator (2025–present)'],
                  'The dated Florida overview lists Ashley Moody as the incumbent US senator since 2025 and explains that the special election fills the final two years of Marco Rubio’s term. It schedules the primary for August 18.'),
    }
    if sys.argv[1] == 'burbridge':
        reviewed_election(
            'Connor Burbridge be the Democratic nominee', '2026 United States Senate election in Rhode Island',
            ['Connor Burbridge, elder care worker',
             'East Providence elder care worker launches US Senate primary against Jack Reed'],
            ['The pre-forecast overview lists elder care worker Connor Burbridge in the Democratic field and cites April 2025 reporting on his primary challenge to Jack Reed. The market concerns Rhode Island’s Democratic Senate nomination.'],
            '2026-09-08T00:00:00Z',
            'The original rules cover the Rhode Island Democratic Senate nomination.',
        )
    elif sys.argv[1] == 'rogers':
        reviewed_election(
            'Mike Rogers win the Republican Primary', 'Mike Rogers (Michigan politician)',
            ['district1           = {{ushr|MI|8|8th}}',
             'Rogers was the Republican nominee in the [[2024 United States Senate election in Michigan]], narrowly losing to'],
            ['The pinned biography records that Mike Rogers previously represented Michigan’s 8th congressional district and was the Republican Senate nominee in 2024, losing narrowly to Elissa Slotkin. The 2026 contract covers the Republican Senate primary.'],
            '2026-08-04T00:00:00Z',
            'The exact rules specify the winner of the Michigan Republican Senate primary and provide for Other if it does not take place.',
        )
    else:
        verify(*cases[sys.argv[1]])
