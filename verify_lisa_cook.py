"""Verify Lisa Cook's Federal Reserve membership forecast."""
from verify_diverse_elections import BASE, acquired, admit, cached_fetch, historical, rows


def verify():
    record = next(row for row in rows(BASE / 'event_inputs.jsonl') if row['event_key'] == 'metaculus:39711')
    background, _ = historical('Lisa Cook', record['forecast_as_of_utc'])
    background['support_quotes'] = [
        'May 23, 2022', 'attempted to remove Cook; the action is currently being contested',
    ]
    documents = [
        ('https://www.supremecourt.gov/opinions/25pdf/25a312_5468.pdf',
         ['Decided June 29, 2026', 'Application for stay denied.']),
        ('https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm',
         ['October 28, 2026', 'Voting against the monetary policy action were Lisa D. Cook']),
        ('https://www.federalreserve.gov/aboutthefed/bios/board/cook.htm',
         ['Lisa D. Cook took office as a member of the Board of Governors', 'She was reappointed to the Board']),
    ]
    outcomes = []
    for url, quotes in documents:
        cached_fetch(url, 'outcome')
        outcomes.append(acquired(url, quotes))
    claim = dict(
        text='The pinned biography records that Cook joined the Federal Reserve Board in May 2022. It describes the president’s August 2025 attempt to remove her as contested in court as of the forecast date.',
        source_ids=[background['source_id']],
    )
    return admit(
        record['event_key'], [background], [claim], outcomes, '2026-11-03T00:00:00Z',
        'The archived Metaculus target concerns actual Board membership before November 3. The attempted removal and the legal dispute are distinct from ceasing to hold the Board seat.',
        'The Supreme Court denied a stay of the order preserving Cook’s seat. The Fed records her voting on October 28 and its official biography corroborates continuing Board service. The official records support No.',
        'The pinned biography establishes the Board seat and the unresolved removal dispute before the forecast.',
        context_level='historical_case_posture',
    )


if __name__ == '__main__':
    verify()
