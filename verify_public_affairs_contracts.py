"""Verify selected public-affairs contracts with pinned pre-forecast context."""
import argparse

from verify_diverse_elections import reviewed_election

CASES = {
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

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('event', choices=CASES)
    reviewed_election(*CASES[parser.parse_args().event])
