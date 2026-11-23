"""Review advancement contracts separately from nomination contracts."""
from verify_diverse_elections import reviewed_election


def alaska(name, quote, background):
    return reviewed_election(
        f'{name} advance from the 2026 Alaska Governor primary election',
        '2026 Alaska gubernatorial election',
        [quote, 'Former Attorney General Treg Taylor announces gubernatorial campaign',
         'Bernadette Wilson, waste management company founder'],
        [background, 'The August 18 nonpartisan primary advances the four candidates with the most votes. The contract asks whether the named candidate advances to the general election and specifies No if the primary does not take place.'],
        '2026-08-18T00:00:00Z',
        f'The matching native condition and complete rules concern {name} advancing from the Alaska gubernatorial primary.',
    )


def fishback():
    return reviewed_election(
        'James Fishback be the Republican nominee for Florida Governor',
        '2026 Florida gubernatorial election',
        ['[[James Fishback]], investment firm founder', 'James Fishback launches campaign for Governor',
         'November 24, 2025'],
        ['The historical Florida election overview lists investment firm founder James Fishback in the Republican field and cites his November 2025 campaign launch.',
         'The frozen contract uses the winner of the August 18 Florida Republican gubernatorial primary and specifies Other if the primary does not occur.'],
        '2026-08-18T00:00:00Z',
        'The matching native condition and complete rules identify Fishback and the Florida Republican primary winner target.',
    )


if __name__ == '__main__':
    import sys
    cases = {
        'walden': ('Bruce Walden', '*Bruce Walden<ref name=":0" />',
                   'The pre-forecast Alaska election overview lists Bruce Walden in the gubernatorial field alongside former state attorney general Treg Taylor and business founder Bernadette Wilson.'),
        'claman': ('Matt Claman', 'state senator from [[Alaska Senate district H|district H]] (2023–present)',
                   'The pre-forecast Alaska election overview identifies gubernatorial candidate Matt Claman as a state senator from District H since 2023.'),
        'devries': ('Edna DeVries', 'mayor of [[Matanuska-Susitna Borough, Alaska|Matanuska-Susitna Borough]] (2021–present)',
                    'The pre-forecast Alaska election overview identifies gubernatorial candidate Edna DeVries as mayor of the Matanuska-Susitna Borough since 2021.'),
    }
    case = sys.argv[1]
    if case == 'fishback':
        fishback()
    else:
        alaska(*cases[case])
