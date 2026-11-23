"""Verify House nomination contracts using pre-forecast election coverage."""
import argparse

from verify_diverse_elections import reviewed_election

CASES = {
    'baldacci': (
        'Joe Baldacci be the Democratic nominee', '2026 United States House of Representatives elections in Maine',
        ["[[Joe Baldacci]], [[Maine Senate|state senator]] from the [[Maine's 9th State Senate district|9th district]] (2020–present)",
         'entered the Democratic primary as a challenger to Golden'],
        ['The pre-forecast election overview lists Joe Baldacci as a state senator from Maine’s 9th district since 2020 and records state auditor Matthew Dunlap’s entry into the nomination contest. The frozen contract concerns Maine’s 2nd congressional district and specifies a June 9 Democratic primary.'],
        '2026-06-09T00:00:00Z',
        'The exact frozen rules cover the Democratic nomination in ME-02 and specify that a post-nomination replacement does not change the settlement.'),
    'thanedar': (
        'Shri Thanedar be the Democratic Nominee', '2026 United States House of Representatives elections in Michigan',
        ['[[Shri Thanedar]], incumbent U.S. representative (2023–present)',
         "[[Donavan McKinney]], state representative from the [[Michigan's 11th House of Representatives district|11th district]]",
         'The 13th district is based solely in [[Wayne County, Michigan|Wayne County]]'],
        ['The pre-forecast election overview places Michigan’s 13th district in Wayne County and identifies Shri Thanedar as the incumbent and state representative Donavan McKinney as a Democratic challenger. The frozen contract specifies the August 4 Democratic primary.'],
        '2026-08-04T00:00:00Z',
        'The exact frozen rules cover the Democratic nomination in MI-13 and specify that a post-nomination replacement does not change the settlement.'),
}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', choices=CASES)
    reviewed_election(*CASES[parser.parse_args().candidate])
