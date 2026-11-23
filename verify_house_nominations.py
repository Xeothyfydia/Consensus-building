"""Verify House nomination contracts using pre-forecast election coverage."""
import argparse

from verify_diverse_elections import reviewed_election

CASES = {
    'reynoso': (
        'Antonio Reynoso be the Democratic nominee', '2026 United States House of Representatives elections in New York',
        ['[[Antonio Reynoso]], [[Brooklyn]] [[Government of New York City#Borough presidents|Borough President]] (2022–present)',
         'NY-7 Congress Race: Antonio Reynoso lands Rep. Pat Ryan backing in race to replace Velázquez'],
        ['The pre-forecast New York election overview identifies Antonio Reynoso as Brooklyn borough president since 2022 and cites dated coverage of his campaign to replace Nydia Velázquez in NY-07. The frozen rules specify a June 23 Democratic primary.'],
        '2026-06-23T00:00:00Z',
        'The frozen target is the Democratic nomination in NY-07 and preserves the post-nomination replacement clause.'),
    'massie': (
        'Thomas Massie be the Republican nominee', 'Thomas Massie',
        ['district      = {{ushr|KY|4|4th}}', 'term_start    = November 6, 2012',
         "to rally support for primary challenger Ed Gallrein"],
        ['The pre-forecast biography identifies Thomas Massie as the KY-04 incumbent since 2012 and records that Donald Trump rallied for his challenger Ed Gallrein in March 2026. The frozen rules schedule the Republican primary for May 19.'],
        '2026-05-19T00:00:00Z',
        'The frozen target is the Republican nomination in KY-04 and preserves the post-nomination replacement clause.'),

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
