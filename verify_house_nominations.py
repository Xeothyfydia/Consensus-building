"""Verify House nomination contracts using pre-forecast election coverage."""
import argparse

from verify_diverse_elections import reviewed_election

CASES = {
    'braun': (
        'John Braun advance to the general election', '2026 United States House of Representatives elections in Washington',
        ['[[John Braun]] (Republican), minority leader of the [[Washington Senate]]',
         'State Sen. John Braun will challenge U.S. Rep. Marie Gluesenkamp Perez'],
        ['The pinned Washington election overview identifies John Braun as the Republican state Senate minority leader and cites 2025 coverage of his challenge to incumbent Marie Gluesenkamp Perez. The frozen rules specify an August 4 top-two primary in WA-03.'],
        '2026-08-04T00:00:00Z',
        'The original rules cover advancement from the nonpartisan WA-03 primary to the general election.'),
    'bilzerian': (
        'Dan Bilzerian be the Republican nominee', 'Dan Bilzerian',
        ["In April 2026, Bilzerian announced that he would be running in the Republican primary for Florida's 6th congressional district against incumbent Representative Randy Fine.",
         'BILZERIAN, DANIEL BRANDON - FEC'],
        ['The pinned biography cites Dan Bilzerian’s FEC candidate record and records his April 2026 announcement that he would challenge incumbent Randy Fine for the FL-06 Republican nomination. The frozen rules schedule the primary for August 18.'],
        '2026-08-18T00:00:00Z',
        'The original rules cover the FL-06 Republican nomination and preserve the post-nomination replacement clause.'),

    'blake': (
        'Michael Blake be the Democratic nominee', '2026 United States House of Representatives elections in New York',
        ["[[Michael Blake (politician)|Michael Blake]], former [[New York state assembly|state assemblymember]]",
         'UNITE HERE Local 100 union endorses Michael Blake over Ritchie Torres for NY-15'],
        ['The pre-forecast overview lists former state assemblymember Michael Blake in the NY-15 Democratic field and cites reporting that UNITE HERE Local 100 endorsed him over Ritchie Torres. The contract covers the June 23 Democratic nomination.'],
        '2026-06-23T00:00:00Z', 'The exact rules concern the NY-15 Democratic nomination.'),
    'stigall': (
        'Chris Stigall be the Republican nominee', '2026 United States House of Representatives elections in Missouri',
        ['[[Chris Stigall]], radio show host', 'Missouri U.S. Rep. Sam Graves to retire'],
        ['The pre-forecast overview identifies radio host Chris Stigall in the MO-06 Republican field and cites coverage of Sam Graves’s retirement and the race for the open seat. The market specifies an August 4 primary.'],
        '2026-08-04T00:00:00Z', 'The exact rules concern the MO-06 Republican nomination.'),
    'manley': (
        'Elijah Manley be the Democratic nominee', '2026 United States House of Representatives elections in Florida',
        ['Elijah Manley, substitute teacher and activist',
         'Broward Activist Elijah Manley Officially Challenging Rep. Cherfilus-McCormick in 2026'],
        ['The pre-forecast overview lists substitute teacher and activist Elijah Manley in the FL-20 Democratic field and cites February 2025 reporting on his challenge to Sheila Cherfilus-McCormick. The contract specifies an August 18 primary.'],
        '2026-08-18T00:00:00Z', 'The exact rules concern the FL-20 Democratic nomination.'),

    'tedford': (
        'Mark Tedford be the Republican nominee', 'Mark Tedford',
        ['|district    = 69th', '|term_start  = November 16, 2022',
         "Republican Party]]'s nomination  to succeed [[Kevin Hern]]"],
        ['The pinned biography places Mark Tedford in Oklahoma’s 69th state House district starting in November 2022 and records his filing for the Republican nomination to succeed Kevin Hern in the U.S. House. The frozen contract covers OK-01.'],
        '2026-06-16T00:00:00Z',
        'The original market rules cover the Republican nomination in OK-01.'),
    'schultz': (
        'Nathanael Schultz be the Republican nominee', '2026 United States House of Representatives elections in Missouri',
        ['Nathanael Schultz, business owner', 'was re-elected with 70.7% of the vote in 2024',
         'Powerful House Republican Joins Retirement Wave'],
        ['The pre-forecast overview lists business owner Nathanael Schultz in the MO-06 Republican field. It records incumbent Sam Graves’s 70.7% share in the 2024 general election and cites March 2026 reporting of his retirement.'],
        '2026-08-04T00:00:00Z',
        'The original market rules cover the Republican nomination in MO-06.'),

    'lasher': (
        'Micah Lasher be the democratic nominee', 'Micah Lasher',
        ["[[New York's 69th State Assembly district|69th]]", 'January 1, 2025',
         'securing victory with 52.82 percent of the vote'],
        ['The pinned biography records Lasher’s service in New York’s 69th Assembly district beginning in January 2025 and his 52.82% vote share in the 2024 Assembly primary. The frozen contract concerns the separate June 23 Democratic nomination contest for NY-12 in the U.S. House.'],
        '2026-06-23T00:00:00Z',
        'The exact frozen rules identify the NY-12 Democratic nomination and preserve the post-nomination replacement clause.'),
    'perez': (
        'Marie Gluesenkamp Perez advance', 'Marie Gluesenkamp Perez',
        ['district            = {{ushr|WA|3|3rd}}', 'term_start          = January 3, 2023'],
        ['The pinned biography identifies Marie Gluesenkamp Perez as the WA-03 House incumbent since January 2023. The frozen rules specify an August 4 nonpartisan primary in which the two highest vote-getters qualify for the general election.'],
        '2026-08-04T00:00:00Z',
        'The exact frozen rules concern advancement from the WA-03 top-two primary.'),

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
