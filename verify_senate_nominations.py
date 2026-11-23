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
    verify(*cases[sys.argv[1]])
