import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import reconstruct_history as history

class ReplayFallbackTests(unittest.TestCase):
 def test_gateway_diagnostics_distinguish_connection_failure_without_recording_error_body(self):
  import io,urllib.error
  from email.message import Message
  headers=Message();headers['Server']='envoy'
  error=urllib.error.HTTPError('https://example.org/',503,'Unavailable',headers,io.BytesIO(b'upstream connect error or disconnect/reset before headers'))
  with patch.object(history.urllib.request,'urlopen',side_effect=error),patch.object(history.time,'sleep'):
   r=history.request('https://example.org/')
  self.assertTrue(r['upstream_connection_failure']);self.assertEqual(r['error_response_server'],'envoy');self.assertNotIn('bytes',r)
 def setUp(self):
  self.candidate=dict(event_id='fixture',original_url='https://example.org/article',forecast_cutoff_utc='2026-05-10T00:00:00+00:00')
  self.index=dict(http_status=200,bytes=json.dumps(dict(archived_snapshots=dict(closest=dict(available=True,status='200',timestamp='20260509140511',url='https://web.archive.org/web/20260509140511/https://example.org/article')))).encode())
  self.payload=dict(http_status=200,final_url='https://web.archive.org/web/20260509140511/https://example.org/article',content_type='text/html',memento_datetime='Sat, 09 May 2026 14:05:11 GMT',content_encoding=None,bytes=b'<html><main>Archived article body.</main></html>',over_size_limit=False)
 def run_fallback(self,payload):
  with tempfile.TemporaryDirectory() as folder,patch.object(history,'ROOT',Path(folder)),patch.object(history,'request',side_effect=[self.index,dict(http_status=503,upstream_connection_failure=True),payload]) as request:
   result=history.lookup(self.candidate)
   self.assertEqual(request.call_count,3)
   return result
 def test_standard_replay_recovers_gateway_failure_without_admitting_evidence(self):
  r=self.run_fallback(self.payload)
  self.assertEqual(r['status'],'archived_payload_retrieved_pending_review');self.assertEqual(r['payload_replay_mode'],'standard_with_archive_wrapper');self.assertFalse(r['eligible_for_model']);self.assertTrue(r['article_body_review_required'])
 def test_fallback_rejects_live_and_post_cutoff_redirects(self):
  for u in ['https://example.org/article','https://web.archive.org/web/20260511000000/https://example.org/article']:
   r=self.run_fallback(dict(self.payload,final_url=u));self.assertEqual(r['status'],'excluded_live_or_post_cutoff_redirect')
 def test_fallback_requires_matching_pre_cutoff_memento(self):
  for value,expected in [(None,'excluded_standard_replay_missing_memento_header'),('not a date','excluded_invalid_memento_header'),('Sun, 10 May 2026 14:05:11 GMT','excluded_post_cutoff_memento_header'),('Fri, 08 May 2026 14:05:11 GMT','excluded_standard_replay_memento_mismatch')]:
   self.assertEqual(self.run_fallback(dict(self.payload,memento_datetime=value))['status'],expected)
 def test_fallback_does_not_accept_challenge_html_or_oversize_content(self):
  self.assertEqual(self.run_fallback(dict(self.payload,bytes=b'<html>Verify you are human</html>'))['status'],'archive_error_or_challenge_page')
  self.assertEqual(self.run_fallback(dict(self.payload,over_size_limit=True))['status'],'payload_exceeds_size_limit')
 def test_rate_limits_and_access_denials_do_not_trigger_alternate_replay(self):
  for status in [429,403]:
   with patch.object(history,'request',side_effect=[self.index,dict(http_status=status)]) as request:
    result=history.lookup(self.candidate)
    self.assertEqual(request.call_count,2);self.assertEqual(result['status'],'pre_cutoff_indexed_payload_unavailable')

if __name__=='__main__':unittest.main()
