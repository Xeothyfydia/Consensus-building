import unittest
from unittest.mock import patch

import reconstruct_history as history


class ArchiveTests(unittest.TestCase):
    def test_only_pre_cutoff_successful_captures_are_eligible(self):
        cutoff = '2026-05-10T00:00:00+00:00'
        good = {'available':True,'status':'200','timestamp':'20260509235959'}
        self.assertTrue(history.eligible_capture(good,cutoff))
        for changes in ({'timestamp':'20260510000000'}, {'timestamp':'20260530140511'},
                        {'status':'404'}, {'available':False}, {'timestamp':'20260509'}):
            self.assertFalse(history.eligible_capture(dict(good,**changes),cutoff))

    def test_tracking_parameters_are_removed_without_changing_meaningful_queries(self):
        self.assertEqual(history.canonical('https://example.org/a?utm_source=x&id=12&trk=y#top'),
                         'https://example.org/a?id=12')

    def test_nearest_future_capture_is_rejected(self):
        import json
        response={'http_status':200,'bytes':json.dumps({'archived_snapshots':{'closest':{
                  'available':True,'status':'200','timestamp':'20260530140511',
                  'url':'https://web.archive.org/web/20260530140511/https://example.org/a'}}}).encode()}
        candidate={'event_id':'example','original_url':'https://example.org/a',
                   'forecast_cutoff_utc':'2026-05-10T00:00:00+00:00'}
        with patch.object(history,'request',return_value=response), patch.object(history.time,'sleep'):
            result=history.lookup(candidate)
        self.assertFalse(result['eligible_for_model'])
        self.assertEqual(result['status'],'excluded_no_pre_cutoff_capture_returned')

    def test_archived_page_redirecting_to_live_site_is_rejected(self):
        import json
        index={'http_status':200,'bytes':json.dumps({'archived_snapshots':{'closest':{
                  'available':True,'status':'200','timestamp':'20260509140511',
                  'url':'https://web.archive.org/web/20260509140511/https://example.org/a'}}}).encode()}
        payload={'http_status':200,'final_url':'https://example.org/a','content_type':'text/html',
                 'bytes':b'<html>Live revised article</html>','over_size_limit':False}
        candidate={'event_id':'example','original_url':'https://example.org/a',
                   'forecast_cutoff_utc':'2026-05-10T00:00:00+00:00'}
        with patch.object(history,'request',side_effect=[index,payload]):
            result=history.lookup(candidate)
        self.assertFalse(result['eligible_for_model'])
        self.assertEqual(result['status'],'excluded_live_or_post_cutoff_redirect')

    def test_verification_screen_is_not_a_retrieved_post(self):
        import json
        capture='20260509140511'
        index={'http_status':200,'bytes':json.dumps({'archived_snapshots':{'closest':{
                  'available':True,'status':'200','timestamp':capture,
                  'url':'https://web.archive.org/web/'+capture+'/https://example.org/a'}}}).encode()}
        payload={'http_status':200,'final_url':'https://web.archive.org/web/'+capture+'id_/https://example.org/a',
                 'content_type':'text/html','memento_datetime':None,
                 'bytes':b'<html>Reddit - Please wait for verification</html>','over_size_limit':False}
        candidate={'event_id':'example','original_url':'https://example.org/a',
                   'forecast_cutoff_utc':'2026-05-10T00:00:00+00:00'}
        with patch.object(history,'request',side_effect=[index,payload]):
            result=history.lookup(candidate)
        self.assertFalse(result['eligible_for_model'])
        self.assertEqual(result['status'],'archive_error_or_challenge_page')


    def test_repeated_url_versions_retain_both_payloads(self):
        import json
        import tempfile
        from pathlib import Path
        capture='20260509140511'
        index={'http_status':200,'bytes':json.dumps({'archived_snapshots':{'closest':{
            'available':True,'status':'200','timestamp':capture,
            'url':'https://web.archive.org/web/'+capture+'/https://example.org/a'}}}).encode()}
        candidate={'event_id':'example','original_url':'https://example.org/a',
                   'forecast_cutoff_utc':'2026-05-10T00:00:00+00:00'}
        results=[]
        with tempfile.TemporaryDirectory() as directory, patch.object(history,'ROOT',Path(directory)):
            for body in [b'Original archived text',b'A later archived version']:
                payload={'http_status':200,'final_url':'https://web.archive.org/web/'+capture+'id_/https://example.org/a',
                         'content_type':'text/plain','memento_datetime':None,'bytes':body,'over_size_limit':False}
                with patch.object(history,'request',side_effect=[index,payload]):
                    results.append(history.lookup(candidate))
            self.assertNotEqual(results[0]['review_payload_file'],results[1]['review_payload_file'])
            self.assertEqual((Path(directory)/results[0]['review_payload_file']).read_bytes(),b'Original archived text')
            self.assertEqual((Path(directory)/results[1]['review_payload_file']).read_bytes(),b'A later archived version')


if __name__=='__main__':
    unittest.main()
