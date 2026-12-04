import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

import build_multi_checkpoint_pilot as b
import fetch_wiki_revision_diffs as f


def row(revid, ts, added=(), removed=(), baseline=False):
    return {'event_key': 'kalshi:TEST', 'title': 'Test page', 'section_filter': None, 'revid': revid,
            'timestamp': ts, 'baseline': baseline, 'wikitext_sha256': 'x', 'edits_that_day': 1,
            'added': [{'section': '', 'text': t} for t in added], 'removed': list(removed), 'sentence_count': 0}


class PilotBuilderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        b.DIFFS = Path(self.tmp.name)
        b.DIFF_DIRS = [b.DIFFS]
        rows = [
            row(1, '2026-03-01T10:00:00Z', baseline=True),
            row(2, '2026-03-02T10:00:00Z', added=['On 2 March 2026, the candidate announced a campaign for the seat.',
                                                  'The incumbent would later lose the primary by a wide margin.']),
            row(3, '2026-03-03T10:00:00Z', added=['A poll released in March 2026 showed the race tied at 45 percent.',
                                                  'Vandal sentence that was removed the next day by editors.']),
            row(4, '2026-03-04T10:00:00Z', removed=['Vandal sentence that was removed the next day by editors.'],
                added=['On 30 June 2026, the candidate won the nomination outright.']),
            row(5, '2026-03-05T10:00:00Z'),
        ]
        (b.DIFFS / 'kalshi_TEST.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in rows))

    def tearDown(self):
        self.tmp.cleanup()

    def test_filters_and_visibility(self):
        audit = []
        entries = b.load_entries('kalshi:TEST', audit)
        texts = [e['text'] for e in entries]
        self.assertIn('On 2 March 2026, the candidate announced a campaign for the seat.', texts)
        self.assertIn('A poll released in March 2026 showed the race tied at 45 percent.', texts)
        issues = {a['issue'] for a in audit}
        self.assertEqual(issues, {'hindsight_wording', 'reverted_next_day', 'date_after_public_at'})
        # 24-hour lag: an entry public on 3 March 10:00 is not visible at 4 March 00:00
        as_of = dt.datetime(2026, 3, 4, tzinfo=dt.timezone.utc)
        visible = [e for e in entries if b.utc(e['public_at_utc']) + b.VISIBILITY_LAG <= as_of]
        self.assertEqual(len(visible), 1)

    def test_scheduled_future_date_allowed(self):
        public = dt.datetime(2026, 3, 1, tzinfo=dt.timezone.utc)
        self.assertFalse(b.mentions_future_as_past('The election will be held on 3 November 2026.', public))
        self.assertTrue(b.mentions_future_as_past('He won the election on 3 November 2026.', public))

    def test_evidence_dates(self):
        published = b.utc('2026-03-02T10:00:00Z')
        item = dict(kind='hard_number', text='Reported rate was 3%.', source_url='https://example.org/report',
                    published_at_utc=published.isoformat(), observed='2026-03-01')
        as_of = published + dt.timedelta(days=1)
        b.validate_evidence('test', item, as_of, as_of)
        for observed, quote, cutoff in [('2026-03-03', as_of, as_of), ('2026-03-01', published, as_of),
                                        ('2026-03-01', as_of, as_of - dt.timedelta(seconds=1))]:
            with self.subTest(observed=observed, quote=quote, cutoff=cutoff), self.assertRaises(ValueError):
                b.validate_evidence('test', dict(item, observed=observed), quote, cutoff)

    def test_table_rows_compare_cells(self):
        a = 'Table row: Source: Cook, Ranking: Lean R, As of: May 7, 2026'
        self.assertFalse(b.same_fact(a, 'Table row: Source: Cook, Ranking: Tossup, As of: Sept 7, 2026', 0.9))
        self.assertTrue(b.same_fact(a, 'Table row: Source: Cook, Ranking: Lean R, As of: Sept 7, 2026', 0.9))
        self.assertTrue(b.same_fact('The candidate announced a run for the seat.',
                                    'The candidate announced a run for this seat.', 0.9))

    def test_trimming_respects_cap(self):
        ev = {'question': 'Q?', 'resolution_criteria': 'R'}
        cp = {'as_of_utc': '2026-05-01T00:00:00+00:00', 'crowd_probability': 0.4}
        many = [{'entry_id': str(i), 'public_at_utc': f'2026-04-{1 + i % 28:02d}T00:00:00Z',
                 'text': 'word ' * 50, 'salient': i % 3 == 0} for i in range(80)]
        kept, dropped = b.select_lines(ev, cp, '', many, None)
        lines = [f"- {e['public_at_utc'][:10]}: {e['text']}" for e in kept]
        self.assertLessEqual(b.count_tokens(b.render(ev, cp, '', lines)), b.TOKEN_CAP)
        self.assertTrue(dropped)
        self.assertEqual(len(kept) + len(dropped), 80)


class FetcherParsingTest(unittest.TestCase):
    RAW = '''== District 7 ==
Intro sentence about the 2026 race in this district.
=== Polling ===
{| class="wikitable"
! Poll source !! Date !! [[Tom Barrett|Barrett]] (R) !! Smith (D)
|-
| [[Emerson College]] || May 1–3, 2026 || style="background:#eee"| 45% || 42%
|}
=== Predictions ===
{| class="wikitable"
! Source !! Ranking !! As of
|-
| [[Cook Political Report|The Cook Political Report]] || {{Tossup}} || May 13, 2026
|}
== District 8 ==
* Someone else entirely, who should not appear here.
== District 70 ==
* Someone else entirely, who should not appear here either.
'''

    def test_section_subsections_tables_and_ratings(self):
        rows = f.sentences(self.RAW, 'District 7')
        texts = [t for _, t in rows]
        self.assertIn('Intro sentence about the 2026 race in this district.', texts)
        self.assertIn('Table row: Poll source: Emerson College, Date: May 1–3, 2026, Barrett (R): 45%, Smith (D): 42%', texts)
        self.assertIn('Table row: Source: The Cook Political Report, Ranking: Tossup, As of: May 13, 2026', texts)
        self.assertFalse(any('Someone else' in t for t in texts))
        self.assertEqual(rows[1][0], 'District 7 > Polling')

    def test_race_rating_templates_and_abbreviations(self):
        self.assertEqual(f.keep_ratings('{{USRaceRating|Lean|D|flip}}'), 'Lean D (flip)')
        self.assertEqual(f.keep_ratings('{{USRaceRating|Safe|R}}'), 'Safe R')
        self.assertEqual(f.keep_ratings('{{Safe R}}'), 'Safe R')
        raw = ('=== Predictions ===\n{| class="wikitable"\n!Source\n!Ranking\n!As of\n|-\n'
               '|align=left|[[Cook Political Report|Cook]]\n|{{USRaceRating|Lean|D|flip}}\n|October 29, 2026\n|}\n'
               '== Primary ==\nLahn won the primary, defeating U.S. Representative Randy Feenstra. Turnout was low.\n')
        texts = [t for _, t in f.sentences(raw)]
        self.assertIn('Table row: Source: Cook, Ranking: Lean D (flip), As of: October 29, 2026', texts)
        self.assertIn('Lahn won the primary, defeating U.S. Representative Randy Feenstra.', texts)

    def test_mediawiki_time_format(self):
        t = dt.datetime(2026, 5, 14, 23, 50, 23, 414537, tzinfo=dt.timezone.utc)
        self.assertEqual(f.mw_time(t), '2026-05-14T23:50:23Z')


if __name__ == '__main__':
    unittest.main()
