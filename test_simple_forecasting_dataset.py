import datetime as dt
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from build_simple_forecasting_dataset import ROOT, OUT, date, probability, label_valid, scope, criteria, event_family, split, verified

def rows(name):return [json.loads(s) for s in (OUT/name).read_text().splitlines() if s.strip()]

class SimplifiedForecastingTests(unittest.TestCase):
    def test_labels_require_explicit_binary_settlement(self):
        base=dict(resolved=True,resolved_to=1,resolution_date='2026-06-01')
        self.assertTrue(label_valid(base))
        for patch in [dict(resolved=False),dict(resolved_to=.99),dict(resolved_to=True),dict(resolution_date='2027-01-01')]:
            self.assertFalse(label_valid(dict(base,**patch)))
    def test_probabilities_are_not_generated_or_percent_guesswork(self):
        self.assertEqual(probability('0.42'),.42)
        for value in [True,False,'42','nan','inf',-0.1]:
            with self.assertRaises((ValueError,TypeError)):probability(value)
    def test_scope_avoids_previous_false_positives(self):
        for title in ['Will a team from LPL (China) win LoL Worlds 2026?','Will we know who Satoshi Nakamoto is within two years of Tyler Cowen’s prediction?','Will China win the FIFA World Cup?','Will Republicans win the Senate if X happens?']:
            self.assertFalse(scope(title),title)
        self.assertTrue(scope('Will the Democrats win the Iowa Senate race in 2026?'))
    def test_rules_may_be_verbatim_dataset_background(self):
        self.assertEqual(criteria(dict(market_info_resolution_criteria='N/A',background='This market resolves Yes if X occurs.'))[0],'This market resolves Yes if X occurs.')
        self.assertIsNone(criteria(dict(background='Some general news.'))[0])
    def test_related_targets_share_folds(self):
        pairs=[('Will the Democratic party win the governorship in Arizona','Will the Democrats win the Arizona governor race in 2026?'),('Who will win the 2026 CA-04 House election?','Will the Democratic Party win the CA-04 House seat?'),('Will the Democrats win the Iowa Senate race in 2026?','Will Republicans win the Iowa Senate race in 2026?'),('Will Biden be the nominee for Senate in X?','Will X win the 2026 California Governor primary election?'),('Will Kim Doo-kyum win the 2026 Ulsan mayoral election?','Will Kim Sang-wook win the 2026 Ulsan mayoral election?'),('Will Lula win the first round of the Brazil election?','Will Renan Santos win the Brazilian presidential election?')]
        pairs.append(('Will Ra\'am win exactly 6 seats in the 2026 Knesset elections?', 'Will Likud win 25-29 seats in the 2026 Israeli legislative election?'))
        for a,b in pairs:self.assertEqual(event_family(dict(question=a)),event_family(dict(question=b)))
    def test_corpus_has_one_record_per_id_and_outcomes_only_as_targets(self):
        inputs=rows('event_inputs.jsonl');audit=rows('provenance_and_labels_DO_NOT_PROMPT.jsonl')
        self.assertGreaterEqual(len(inputs),100)
        ids=[r['event_key'] for r in inputs];self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(set(ids),{r['event_key'] for r in audit})
        prohibited={'label','resolved_to','resolution_explanation','sota_forecast_probability','sota_summary_rationale','checkpoint_id','expert_analysis'}
        for r in inputs:self.assertFalse(prohibited&r.keys())
        allrows=[];foldfamilies=[]
        for fold in ('train','validation','test'):
            rs=rows(fold+'.jsonl');allrows+=rs;foldfamilies.append({r['family'] for r in rs})
            for r in rs:
                self.assertEqual(split(r['family']),fold)
                self.assertIn(r['label'],(0,1))
                self.assertFalse(prohibited&r['input'].keys())
        excluded={r['event_key'] for r in json.loads((OUT/'verification/excluded_events_DO_NOT_PROMPT.json').read_text())}
        self.assertEqual(set(ids)-excluded,{r['event_key'] for r in allrows})
        self.assertFalse(excluded & {r['event_key'] for r in rows('approved_training_export.jsonl')})
        for i,a in enumerate(foldfamilies):
            for b in foldfamilies[i+1:]:self.assertFalse(a&b)
    def test_forecasts_precede_resolution_and_match_public_files(self):
        import gzip
        audit={r['event_key']:r for r in rows('provenance_and_labels_DO_NOT_PROMPT.jsonl')}
        original={r['file_provenance']['url']:r for r in json.loads((ROOT/'training_data/original_rounds.json').read_text())}
        proofs=json.loads((ROOT/'training_data/numeric_baseline_v1/pinned_file_verification_DO_NOT_PROMPT.json').read_text())
        source={}
        for proof in proofs:
            doc=verified(ROOT/proof['cache_file'],proof['expected_sha256'],True)
            source[proof['url']]={f"{q['source']}:{q['id']}":q for q in doc['questions']}
        for r in rows('event_inputs.jsonl'):
            a=audit[r['event_key']];proof=a['question_source'];q=source[proof['url']][r['event_key']]
            self.assertEqual(r['crowd_probability'],float(q['freeze_datetime_value']))
            self.assertEqual(r['question'],q['question'])
            self.assertEqual(r['resolution_criteria'],criteria(q)[0])
            self.assertLessEqual(date(r['crowd_observed_at_utc']),date(r['forecast_as_of_utc']))
            self.assertLess(date(r['forecast_as_of_utc']),date(a['provider_resolution_date'])-dt.timedelta(days=7))
    def test_modified_source_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.json';p.write_text('{"label":0}')
            with self.assertRaises(ValueError):verified(p,hashlib.sha256(b'{"label":1}').hexdigest())
    def test_active_dataset_is_simplified(self):
        registry=json.loads((ROOT/'training_data/ACTIVE_CORPUS.json').read_text())
        self.assertEqual(registry['active_dataset']['directory'],'simple_forecasting_v1/verification')
        status=json.loads((OUT/'STATUS.json').read_text())
        self.assertTrue(status['provider_labelled_data_prepared']);self.assertFalse(status['training_data_ready']);self.assertFalse(status['training_started'])
        self.assertFalse(status['checkpoints_required']);self.assertFalse(status['expert_analysis_required'])

if __name__=='__main__':unittest.main()
