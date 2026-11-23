import copy
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from verify_senate_rollcall_absence import INDEX,selected_rollcalls,verify_rollcall_sources
from verify_simple_forecasting_events import ROOT,BASE,OUT,rows,digest,validate_review

class SenateRollCallEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources=json.loads((OUT/'mcconnell_rollcall_check_DO_NOT_PROMPT.json').read_text())['outcome_sources']

    def changed_member(self,directory,category=None,member_id=None):
        sources=copy.deepcopy(self.sources)
        source=next(s for s in sources if s['source_url']!=INDEX)
        doc=ET.fromstring((ROOT/source['payload_file']).read_bytes())
        member=next(m for m in doc.findall('./members/member') if m.findtext('lis_member_id')=='S174')
        if category is not None:member.find('vote_cast').text=category
        if member_id is not None:member.find('lis_member_id').text=member_id
        body=ET.tostring(doc)
        p=Path(directory)/'rollcall.xml';p.write_bytes(body)
        source['payload_file']=str(p.relative_to(ROOT));source['payload_sha256']=digest(body)
        return sources

    def test_complete_official_window_supports_no(self):
        self.assertEqual(verify_rollcall_sources(self.sources),0)
        for source in self.sources:
            self.assertTrue((ROOT/source['payload_file']).resolve().is_relative_to((OUT/'official_rollcall_snapshots_DO_NOT_PROMPT').resolve()))

    def test_missing_or_duplicate_vote_cannot_prove_absence(self):
        with self.assertRaisesRegex(ValueError,'Missing roll-call evidence'):verify_rollcall_sources(self.sources[:-1])
        with self.assertRaisesRegex(ValueError,'Duplicate roll-call proof'):verify_rollcall_sources(self.sources+[self.sources[-1]])

    def test_one_actual_vote_reverses_result_and_blocks_no_export(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'work') as d:
            sources=self.changed_member(d,category='Yea')
            self.assertEqual(verify_rollcall_sources(sources),1)
            review=copy.deepcopy(next(r for r in json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text()) if r['event_key']=='metaculus:44547'))
            review['outcome_sources']=sources
            original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']==review['event_key'])
            audit=next(r for r in rows(BASE/'provenance_and_labels_DO_NOT_PROMPT.jsonl') if r['event_key']==review['event_key'])
            with self.assertRaisesRegex(ValueError,'computation disagrees'):validate_review(review,original,audit)

    def test_missing_identity_or_unknown_category_is_not_absence(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'work') as d:
            with self.assertRaisesRegex(ValueError,'identity missing'):verify_rollcall_sources(self.changed_member(d,member_id='NOT-MCCONNELL'))
            with self.assertRaisesRegex(ValueError,'Unknown senator vote category'):verify_rollcall_sources(self.changed_member(d,category='Unclassified'))

    def test_present_is_not_one_of_the_questions_qualifying_votes(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'work') as d:
            self.assertEqual(verify_rollcall_sources(self.changed_member(d,category='Present')),0)

    def test_strict_vote_date_boundaries_and_session_binding(self):
        body=b'<vote_summary><congress>119</congress><session>2</session><congress_year>2026</congress_year><votes><vote><vote_number>1</vote_number><vote_date>10-Jul</vote_date></vote><vote><vote_number>2</vote_number><vote_date>11-Jul</vote_date></vote><vote><vote_number>3</vote_number><vote_date>1-Sep</vote_date></vote></votes></vote_summary>'
        self.assertEqual(selected_rollcalls(body),{2:dt.date(2026,7,11)})
        with self.assertRaisesRegex(ValueError,'Wrong official Senate session'):selected_rollcalls(body.replace(b'<session>2',b'<session>1'))

if __name__=='__main__':unittest.main()
