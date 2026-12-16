"""No GPU or real validation labels required."""
import tempfile
import unittest
from unittest.mock import patch
import run


class Check(unittest.TestCase):
    def test_prepare(self):
        examples, rows = run.prepare()
        self.assertEqual(len(examples), 2061)
        by = {r['checkpoint_id']:r for r in rows}
        for r in rows:
            a,b = [arm[1]['content'] for arm in r['arms']]
            if r['prior']:
                old = by[r['prior']]
                self.assertEqual(old['event_key'],r['event_key'])
                self.assertLess(old['as_of_utc'],r['as_of_utc'])
                self.assertIn(run.NOTE,b)
                self.assertEqual(a.split('Crowd probability for Yes: ')[1].split()[0],
                                 b.split('Crowd probability for Yes: ')[1].split()[0])
            else:
                self.assertEqual(a,b)

    def test_score(self):
        rows = [dict(checkpoint_id=i,event_key=i,crowd_probability=.5,
                     family='A' if i<2 else 'B',prior='old') for i in range(3)]
        report = run.score(rows,[{0:0,1:0,2:1},{0:0,1:None,2:0}],{0:0,1:0,2:0})['all']
        self.assertEqual(report['complete_only']['n'],2)
        self.assertEqual(report['crowd_fallback']['family']['brier']['standard'],.5)
        self.assertAlmostEqual(report['crowd_fallback']['checkpoint']['brier']['standard'],1/3)
        self.assertEqual(report['crowd_fallback']['family']['gain95']['comparison_vs_standard'][0],.4375)

    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(run,'ROOT',run.Path(tmp)):
            path=run.ROOT/'manifest.json'
            run.lock(path,{'x':1})
            run.lock(path,{'x':1})
            with self.assertRaises(AssertionError):
                run.lock(path,{'x':2})
            (run.ROOT/'adapter').mkdir()
            for name in ['adapter_model.safetensors','adapter_config.json']:
                (run.ROOT/'adapter'/name).write_bytes(b'test')
            run.lock(run.ROOT/'trained.json',run.adapter_info())
            with patch.object(run.train,'run') as trainer:
                run.fit([],run.ROOT)
                trainer.assert_not_called()
                (run.ROOT/'adapter/adapter_config.json').write_bytes(b'changed')
                with self.assertRaises(AssertionError):
                    run.fit([],run.ROOT)


if __name__=='__main__':
    unittest.main()
