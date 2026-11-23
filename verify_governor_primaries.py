"""Review named gubernatorial primary contracts with dated candidate context."""
from verify_diverse_elections import reviewed_election


def benson():
    return reviewed_election(
        'Jocelyn Benson win the 2026 Michigan Governor Democratic primary',
        'Jocelyn Benson',
        ['Secretary of State of Michigan]]', '| term_start         = January 1, 2019',
         'she announced her candidacy for  Michigan governor',
         'who is term-limited and ineligible to run again.'],
        ['Before the July 5 forecast, Jocelyn Benson was Michigan secretary of state, in office since January 2019. She had announced a campaign for governor to succeed term-limited incumbent Gretchen Whitmer.',
         'The frozen rules specify the August 4 Democratic gubernatorial primary and its overall winner, including a runoff if needed. The outcome concerns the party nomination.'],
        '2026-08-04T00:00:00Z',
        'The exact condition and frozen rules identify Benson in the Michigan Democratic primary for governor, including the runoff and cancellation clauses.',
    )


def weiser():
    return reviewed_election(
        'Phil Weiser win the 2026 Colorado Governor Democratic primary', 'Phil Weiser',
        ['Attorney General of Colorado]]', 'Weiser announced his candidacy to replace term-limited',
         'Weiser won 90% of the delegate vote', 'Colorado Democratic primary on June 30th'],
        ['Colorado attorney general Phil Weiser announced his gubernatorial campaign in January 2025 to succeed term-limited Jared Polis. The March 28 Democratic assembly gave Weiser 90% of its delegate vote and the top ballot position. That assembly result was a pre-primary development.',
         'The contract concerns the overall winner of the June 30 Democratic primary, including any runoff. Assembly delegates did not decide the primary outcome.'],
        '2026-06-30T00:00:00Z', 'Exact native rules and condition identify the Colorado Democratic gubernatorial primary and its overall winner.')


def demuth():
    return reviewed_election(
        'Lisa Demuth win the 2026 Minnesota Governor Republican primary', 'Lisa Demuth',
        ['62nd [[Speaker of the Minnesota House of Representatives]]',
         'In November 2025, Demuth announced her candidacy for the Republican nomination',
         'selected attorney Ryan Wilson as her running mate'],
        ['Minnesota House speaker Lisa Demuth announced her bid for the Republican gubernatorial nomination in November 2025 and selected attorney Ryan Wilson as her running mate.',
         'The contract concerns the overall winner of the August 11 Republican primary. It preserves the runoff and no-primary clauses.'],
        '2026-08-11T00:00:00Z', 'Exact native rules and condition identify Demuth in the Minnesota Republican primary for governor.')


def lindell():
    return reviewed_election(
        'Mike Lindell win the 2026 Minnesota Governor Republican primary', '2026 Minnesota gubernatorial election',
        ['*[[Mike Lindell]], founder and CEO of [[My Pillow, Inc.|My Pillow]]',
         'Running mate: Phillip Parrish'],
        ['The historical election overview lists MyPillow founder Mike Lindell in the Republican field and names Phillip Parrish as his running mate.',
         'The contract concerns the overall winner of the August 11 Republican gubernatorial primary, including a runoff if required. A campaign announcement or party convention result does not determine that vote.'],
        '2026-08-11T00:00:00Z', 'Exact native rules and condition identify Lindell in the Minnesota Republican gubernatorial primary.')


def barnes():
    return reviewed_election(
        'Mandela Barnes win the 2026 Wisconsin Governor Democratic primary', '2026 Wisconsin gubernatorial election',
        ['*[[Mandela Barnes]], former [[Lieutenant Governor of Wisconsin|lieutenant governor]] (2019–2023)',
         'nominee for U.S. Senate in [[2022 United States Senate election in Wisconsin|2022]]'],
        ['The historical Democratic field lists Mandela Barnes, Wisconsin lieutenant governor from 2019 through 2023 and the party’s 2022 US Senate nominee.',
         'The August 11 contract concerns winning the Democratic gubernatorial primary, with its runoff and no-primary clauses preserved. The earlier Senate nomination provides political background.'],
        '2026-08-11T00:00:00Z', 'Exact native rules and condition identify Barnes in the Wisconsin Democratic gubernatorial primary.')


def steen():
    return reviewed_election(
        'Adam Steen win the 2026 Iowa Governor Republican primary', '2026 Iowa gubernatorial election',
        ['Adam Steen, former director of the Iowa Department of Administrative Services (2021–2025)',
         'State Rep. Dean Fisher endorses Adam Steen for Iowa governor'],
        ['The historical Iowa election overview lists Adam Steen, who directed the state Department of Administrative Services from 2021 to 2025. It records an endorsement from state representative Dean Fisher.',
         'The contract asks whether Steen wins the June 2 Republican gubernatorial primary, with the runoff and no-primary clauses preserved.'],
        '2026-06-02T00:00:00Z', 'Exact native rules and condition identify Steen in the Iowa Republican gubernatorial primary.')


def terlaje():
    return reviewed_election(
        'Therese Terlaje win the 2026 Guam Governor Democratic primary', '2026 Guam gubernatorial election',
        ['[[Therese Terlaje]], territorial legislator (2017–present) and former speaker of the [[Guam Legislature]]',
         '| candidate={{ubl|[[Therese Terlaje]]|[[Sabina Perez]]}}'],
        ['The dated Guam election overview identifies Therese Terlaje as a territorial legislator since 2017 and a former legislative speaker. It lists her ticket with Sabina Perez.',
         'The frozen contract covers the August 1 Democratic primary for governor, including any runoff.'],
        '2026-08-01T00:00:00Z', 'Exact native rules and condition identify Terlaje in the Guam Democratic primary for governor.')


def tennessee(name, party, quote, background):
    return reviewed_election(
        f'{name} win the 2026 Tennessee Governor {party} primary', '2026 Tennessee gubernatorial election',
        [quote],
        [background, f'The contract concerns the overall winner of the August 6 Tennessee {party} gubernatorial primary and retains the runoff and cancellation clauses.'],
        '2026-08-06T00:00:00Z', f'The exact condition and complete frozen rules concern {name} in the Tennessee {party} gubernatorial primary.')


if __name__ == '__main__':
    import sys
    reviews = {'benson': benson, 'weiser': weiser, 'demuth': demuth, 'lindell': lindell,
               'barnes': barnes, 'steen': steen, 'terlaje': terlaje}
    reviews.update(
        green=lambda: tennessee('Jerri Green', 'Democratic',
            '*Jerri Green, [[Memphis City Council|Memphis city council]]or from the 2nd district',
            'The pinned election overview lists Jerri Green in the gubernatorial field and identifies her as the Memphis city council member for District 2.'),
        atwater=lambda: tennessee('Carnita Atwater', 'Democratic',
            '*Carnita Atwater, museum president, candidate for [[Governor of Tennessee|governor]] in [[2022 Tennessee gubernatorial election|2022]]',
            'The pinned election overview lists Carnita Atwater, a museum president who previously ran for governor in 2022.'),
        rose=lambda: tennessee('John Rose', 'Republican',
            '[[John Rose (Tennessee politician)|John Rose]], [[U.S. representative]] from {{ushr|TN|6}} (2019–present)',
            'The pinned election overview lists John Rose in the gubernatorial field and identifies his prior office as US representative for Tennessee’s sixth district since 2019.'),
    )
    reviews[sys.argv[1] if len(sys.argv) > 1 else 'benson']()
