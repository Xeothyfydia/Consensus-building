"""Verify named candidates in finalized Kalshi general-election markets."""
import argparse
import json

from verify_diverse_elections import BASE, ROOT, acquired, admit, cached_fetch, historical, normalize, rows

CASES = {
    'KXMAYORLA-26-NRAM': (
        '2026 Los Angeles mayoral election',
        ['With 93% of the vote tabulated on 8 June, election observers concluded that Bass and Raman advanced to a runoff election',
         'will be held on November 3, 2026 to elect the'],
        'The pre-forecast overview records that Nithya Raman and incumbent Karen Bass advanced to the Los Angeles mayoral runoff based on June primary returns. It schedules the general election for November 3.',
        'City of Los Angeles (https://lacity.gov/).',
    ),
    'KXTXRAILROAD-26-BFRE': (
        '2026 Texas elections',
        ['French narrowly won the runoff 50.6% to 49.4%.',
         'French will face state representative [[Jon Rosenthal]] in the general election.'],
        'The pre-forecast overview records Bo French winning the Republican Railroad Commission primary runoff 50.6% to 49.4% and facing state representative Jon Rosenthal in the general election.',
        'Texas Secretary of State (https://www.sos.state.tx.us/).',
    ),
    'KXMDSD2-26-EBUR': (
        '2026 Maryland Senate election',
        ['| candidate2 = Eric Van Buren', '*Eric Van Buren, paralegal',
         '|{{party shading/Democratic}}|Eric Van Buren (D)'],
        'The pre-forecast Maryland Senate election overview identifies Eric Van Buren, a paralegal, as the Democratic candidate in District 2. The frozen market concerns winning the general election.',
        'Maryland Board of State Canvassers (https://sos.maryland.gov/pages/election/canvassers.aspx).',
    ),
}


def verify(ticker):
    title, quotes, context, certifier = CASES[ticker]
    record = next(row for row in rows(BASE / 'event_inputs.jsonl') if row['event_key'] == f'kalshi:{ticker}')
    url = f'https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}'
    payload = cached_fetch(url, 'outcome')
    market = json.loads((ROOT / payload['payload_file']).read_bytes())['market']
    rule = normalize(' '.join([market['rules_primary'], market['rules_secondary']]))
    original = normalize(record['resolution_criteria'])
    if original != f'{rule} Outcome verified from {certifier}':
        raise ValueError(f'Archived payout rules differ for {ticker}')
    settlement = acquired(url, [ticker, '"status":"finalized"', json.dumps(market['result'])])
    background, _ = historical(title, record['forecast_as_of_utc'])
    background['support_quotes'] = quotes
    claims = [dict(text=context, source_ids=[background['source_id']])]
    return admit(
        record['event_key'], [background], claims, [settlement], '2026-11-03T00:00:00Z',
        'The exact ticker and native payout rules match the frozen candidate-winner criterion. The archived certification-source footer is preserved.',
        f'Kalshi finalized the exact contract as {market["result"]}.',
        'The pinned overview provides candidate and general-election context before the forecast.',
        label_evidence_kind='native_platform_settlement',
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker', choices=CASES)
    verify(parser.parse_args().ticker)
