"""Verify the Watson mail-ballot contract against the Supreme Court opinion."""
from verify_diverse_elections import BASE, acquired, admit, cached_fetch, exact_native, historical, rows


def verify():
    record = next(row for row in rows(BASE / 'event_inputs.jsonl')
                  if row['question'].startswith('SCOTUS bars counting mail ballots'))
    background, _ = historical('Watson v. Republican National Committee', record['forecast_as_of_utc'])
    background['support_quotes'] = [
        'federal election-day statutes require ballots for federal office to be both cast and received by Election Day',
        "preempt]] Mississippi's law",
    ]
    cached_fetch('https://www.supremecourt.gov/opinions/25pdf/24-1260_g3cn.pdf', 'outcome')
    opinion = acquired(
        'https://www.supremecourt.gov/opinions/25pdf/24-1260_g3cn.pdf',
        ['Decided June 29, 2026', 'counting absentee ballots postmarked by election day'],
    )
    settlement, _ = exact_native(record)
    claim = dict(
        text='The pinned case history reports that in October 2024 the Fifth Circuit held that federal election-day statutes required federal ballots to be received by Election Day and preempted Mississippi’s law. The forecast concerns the Supreme Court’s subsequent decision in that same case.',
        source_ids=[background['source_id']],
    )
    return admit(
        record['event_key'], [background], [claim], [opinion, settlement], '2026-06-29T00:00:00Z',
        'The frozen question specifies Watson and the Supremacy Clause issue concerning receipt after Election Day, with an August 1 deadline.',
        'On June 29 the Supreme Court held that the federal election-day statutes allowed Mississippi to count absentee ballots postmarked by election day and received within the state’s grace period. This supports No, matching the exact native settlement.',
        'The pinned lower-court history supplies the case posture before the forecast. The Supreme Court opinion is retained as outcome evidence.',
        context_level='historical_case_posture',
        label_evidence_kind='primary_document_and_native_settlement',
    )


if __name__ == '__main__':
    verify()
