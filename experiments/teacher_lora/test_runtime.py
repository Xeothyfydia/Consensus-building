import json
import unittest

from experiments.teacher_lora.runtime import ParseError, adjust, messages, parse, teacher_target


class TeacherSchemaTests(unittest.TestCase):
    packet = {"evidence": [{"text": "Sample claim", "source_ids": ["a"]}]}
    answer = {"evidence": [1], "counterpoint": [], "rationale": "Sample rationale", "log_odds_shift": 0}

    def test_derive_judgment(self):
        for shift, judgment in [(0, "no_change"), (-0.1, "crowd_too_high"), (0.1, "crowd_too_low")]:
            with self.subTest(shift=shift):
                answer = dict(self.answer, log_odds_shift=shift)
                self.assertEqual(parse(json.dumps(answer), self.packet)["judgment"], judgment)

    def test_parse_failures(self):
        cases = [
            ("{", "malformed_json"),
            (json.dumps(dict(self.answer, judgment="no_change")), "invalid_fields"),
            (json.dumps(dict(self.answer, log_odds_shift=0.6)), "invalid_shift"),
            (json.dumps(dict(self.answer, evidence=[])), "invalid_citation_count"),
            (json.dumps(dict(self.answer, evidence=[2])), "invalid_claim_id"),
            (json.dumps(dict(self.answer, rationale="")), "invalid_rationale"),
        ]
        for raw, category in cases:
            with self.subTest(category=category), self.assertRaises(ParseError) as raised:
                parse(raw, self.packet)
            self.assertEqual(raised.exception.category, category)

    def test_legacy_teacher_targets(self):
        legacy = dict(self.answer, judgment="no_change")
        self.assertEqual(teacher_target(legacy, self.packet), self.answer)
        self.assertIn("judgment", legacy)
        with self.assertRaisesRegex(ParseError, "Inconsistent judgment"):
            teacher_target(dict(legacy, log_odds_shift=-0.1), self.packet)
        self.assertNotIn("judgment", messages(self.packet)[0]["content"])

    def test_crowd_fallback(self):
        for crowd in (0, 0.31, 1):
            self.assertAlmostEqual(adjust(crowd, 0), crowd)
