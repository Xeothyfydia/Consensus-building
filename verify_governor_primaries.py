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


if __name__ == '__main__':
    benson()
