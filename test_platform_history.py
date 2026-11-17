import unittest
from collect_platform_history import safe_candles,safe_trade,comment_record

class HistoricalFilters(unittest.TestCase):
    def test_candle_cannot_overlap_cutoff(self):
        self.assertEqual(safe_candles([{'end_period_ts':99},{'end_period_ts':100},{'end_period_ts':101}],100),[{'end_period_ts':99}])
    def test_late_edits_fills_and_limit_orders_excluded(self):
        base={'createdTime':90,'amount':-1,'probAfter':0.4}
        self.assertTrue(safe_trade(base,100))
        for extra in [{'updatedTime':101},{'fills':[{'timestamp':101}]},{'limitProb':0.4},{'probAfter':float('nan')},{'createdTime':100}]:
            self.assertFalse(safe_trade(dict(base,**extra),100))
    def test_comment_creation_does_not_authenticate_text(self):
        row={'id':'a','createdTime':90,'content':{'type':'doc','content':[{'type':'text','text':'Reasons stated by author.'}]},'commentorPositionProb':0.99}
        result=comment_record(row,100)
        self.assertFalse(result['eligible_for_model'])
        self.assertNotIn('commentorPositionProb',result)
        self.assertIsNone(comment_record(dict(row,createdTime=101),100))
        self.assertEqual(comment_record(dict(row,editedTime=101),100)['historical_eligibility'],'excluded_post_cutoff_edit')

if __name__=='__main__':unittest.main()
