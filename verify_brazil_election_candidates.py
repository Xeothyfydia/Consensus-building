"""Verify named Brazilian nomination, runoff and governor markets."""
import argparse

from verify_diverse_elections import reviewed_election

BRAZIL = '2026 Brazilian general election'
CASES = {
    'lula': (
        "Workers' Party nominate Lula", BRAZIL,
        ['General elections will be held in [[Brazil]] on 4 October 2026',
         "Incumbent president [[Luiz Inácio Lula da Silva]] of the [[Workers' Party (Brazil)|Workers' Party]]",
         'announced his intention to seek re-election'],
        ['The pre-forecast overview schedules the general election for October 4 and records incumbent Workers’ Party president Lula’s intention to seek another term. The contract requires a qualifying candidacy registration filing by the party or a coalition or federation that includes it.'],
        '2026-08-15T22:00:00Z',
        'The frozen criteria cover the qualifying RRC filing by 7 p.m. Brasília time, including coalition and federation filings and excluding individual RRCI filings.'),
    'neto': (
        'ACM Neto win the 2026 Bahia', 'Antônio Carlos Magalhães Neto',
        ["commonly known as '''ACM Neto'''", 'Neto ran in the [[2022 Bahia gubernatorial election]]',
         'winning 47.21% of the vote'],
        ['The pinned biography identifies Antônio Carlos Peixoto de Magalhães Neto as ACM Neto and records his 47.21% vote share in his unsuccessful 2022 Bahia gubernatorial campaign. The 2026 contract covers the October 4 election and an October 25 runoff if needed.'],
        '2026-10-04T00:00:00Z',
        'The frozen rules cover the overall winner of the Bahia gubernatorial election, including a possible runoff, and exclude interim appointments.'),
    'michelle': (
        'Michelle Bolsonaro qualify', BRAZIL,
        ['! Withdrawn or declined to be candidates\n|-\n|\n* [[Joaquim Barbosa]]',
         '[[Michelle Bolsonaro]], [[First Lady of Brazil]] (2019–2023)',
         'using the [[two-round system]]'],
        ['The pre-forecast election overview describes Brazil’s two-round presidential system and lists former first lady Michelle Bolsonaro under withdrawn or declined presidential contenders.'],
        '2026-10-04T00:00:00Z',
        'The frozen rules count a runoff berth or an outright first-round win for Michelle Bolsonaro.'),
}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', choices=CASES)
    reviewed_election(*CASES[parser.parse_args().candidate])
