"""Verify selected Brazilian Senate ranking contracts."""
import argparse

from verify_diverse_elections import BASE, admit, check_source, exact_native, historical, rows

CASES = {
    'Delegado André David': ('André David', 'Sergipe', 'second-most',
                             ['conhecido como', 'foi oficializado pelo Republicanos como candidato ao [[Senado Federal]] por Sergipe',
                              'companheiro de chapa para as duas vagas destinadas ao estado'],
                             'André David Caldas Rosa Rodrigues, known as Delegado André David, was nominated by Republicanos for one of Sergipe’s two Federal Senate seats alongside Eduardo Amorim.'),

    'André Moura': ('André Moura', 'Sergipe', 'most',
                    ['1 February 2011', '31 January 2019', 'constituency = [[Sergipe]]'],
                    'André Moura represented Sergipe in the Chamber of Deputies from 2011 to 2019.'),
    'Capitão Contar': ('Renan Contar', 'Mato Grosso do Sul', 'second-most',
                       ['Renan Barbosa Contar', 'nickname         = Capitão Contar',
                        '[[state deputy]] for [[Mato Grosso do Sul]] from 2019 to 2023'],
                       'Renan Barbosa Contar, known as Capitão Contar, served as a Mato Grosso do Sul state deputy from 2019 to 2023.'),
    'Sanderson': ('Sanderson (politician)', 'Rio Grande do Sul', 'second-most',
                  ['Ubiratan Antunes Sanderson', 'constituency = [[Rio Grande do Sul]]',
                   'serving as a member of the [[Chamber of Deputies (Brazil)|Chamber of Deputies]] since 2019'],
                  'Ubiratan Antunes Sanderson represented Rio Grande do Sul in the Chamber of Deputies starting in 2019.'),

    'Gaguim': ('Carlos Gaguim', 'Tocantins', 'second-most',
               ['better known as', 'From 2009 to 2010, he served as [[governor of Tocantins]]',
                'serving as a member of the [[Chamber of Deputies (Brazil)|Chamber of Deputies]] since 2015'],
               'Carlos Henrique Amorim, known as Gaguim, represented Tocantins in the Chamber of Deputies from 2015 and served as governor from 2009 to 2010.'),
    'Roseana Sarney': ('Roseana Sarney', 'Maranhão', 'most',
                      ['[[Federal Senate (Brazil)|Senator]] for [[Maranhão]]', '1 February 2003',
                       '17 April 2009', '[[List of Governors of Maranhão|Governor of Maranhão]]'],
                      'Roseana Sarney represented Maranhão in the Federal Senate from 2003 to 2009 and previously served as governor of Maranhão.'),
    'André do Prado': ('André do Prado', 'São Paulo', 'second-most',
                       ['President of the [[Legislative Assembly of São Paulo]]',
                        '15 March 2023', 'reelected in 2014, 2018 and 2022'],
                       'André do Prado became president of the São Paulo Legislative Assembly in March 2023 after winning reelection to the assembly in 2014, 2018 and 2022.'),
}


def verify(name):
    title, state, rank, quotes, career = CASES[name]
    record = next(row for row in rows(BASE / 'event_inputs.jsonl')
                  if f'{name} win the {rank} votes in the 2026 {state} Senate election' in row['question'])
    cutoff = record['forecast_as_of_utc']
    biography, _ = historical(title, cutoff, language='pt' if name == 'Delegado André David' else 'en')
    biography['support_quotes'] = quotes
    election, _ = historical('2026 Brazilian general election', cutoff)
    election['support_quotes'] = ['54 of the 81 seats in the [[Federal Senate (Brazil)|Federal Senate]]']
    for source in (biography, election):
        check_source(source, cutoff)
    claims = [
        dict(text=career, source_ids=[biography['source_id']]),
        dict(text='The pre-forecast national election overview lists 54 of 81 Federal Senate seats for election.',
             source_ids=[election['source_id']]),
    ]
    outcome, market = exact_native(record)
    return admit(
        record['event_key'], [biography, election], claims, [outcome], '2026-10-04T00:00:00Z',
        f'The exact condition and frozen rules name {name} and rank candidates by valid votes in {state}, with the target being the candidate with the {rank} votes. The rules preserve the alphabetical tie-break and TSE fallback.',
        f'The closed, UMA-resolved native contract reports settlement vector {market["outcomePrices"]}, matching the dataset label.',
        'Pinned pre-forecast sources establish the named candidate’s connection to the state and the scale of the national Senate contest.',
        limits=['Candidate and institutional background without a candidate polling series.',
                'Outcome independently corroborated from the native settlement, with official vote totals outside this review.'],
        context_level='historical_election_and_career_context',
        label_evidence_kind='native_platform_settlement',
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', choices=CASES)
    verify(parser.parse_args().candidate)
