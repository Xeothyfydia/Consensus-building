"""Non-US-election event-specific verification decisions and source helpers."""
import json
from acquire_simple_verification_sources import fetch
from curate_simple_event_verification import acquired, admit
from verify_simple_forecasting_events import ROOT, BASE, OUT, rows, normalize

def dated_document(url,quotes,publication_date,available,identity):
 source=acquired(url,quotes)
 source.update(availability_kind='versioned_public_document',publication_date_quote=publication_date,available_at_utc=available,document_identity=identity)
 return source

def japan_rate():
 key='kalshi:KXCBDECISIONJAPAN-26SEP17-H25'
 july='https://www.boj.or.jp/en/mopo/mpmdeci/mpr_2026/k260731a.pdf'
 outlook='https://www.boj.or.jp/en/mopo/outlook/gor2607b.pdf'
 september='https://www.boj.or.jp/en/mopo/mpmdeci/mpr_2026/k260918a.pdf'
 native='https://api.elections.kalshi.com/trade-api/v2/markets/KXCBDECISIONJAPAN-26SEP17-H25'
 a=dated_document(july,['July 31, 2026','around 1.0 percent','by an 8-1 majority vote','around 1.25 percent','The proposal was defeated'],'July 31, 2026','2026-08-01T00:00:00Z','BOJ July 31, 2026 Statement on Monetary Policy, fixed k260731a.pdf')
 b=dated_document(outlook,['Monday, August 3, 2026','clearly above 2 percent','rise in crude oil prices','underlying CPI inflation is expected to increase gradually'],'Monday, August 3, 2026','2026-08-03T05:00:00Z','BOJ July 2026 Outlook English translation, explicit August 3 release embargo')
 claims=[dict(text='The Bank of Japan’s July 31, 2026 policy statement set its uncollateralized overnight call-rate guideline at around 1.0%, by an 8–1 vote. A proposal for 1.25% was defeated. The dissent was a proposal, not the adopted policy. This establishes the policy-rate baseline before the August 30 forecast.',source_ids=[a['source_id']]),dict(text='The English July Outlook, explicitly released on August 3, projected moderate growth and inflation clearly above 2% from the second half of fiscal 2026, citing factors including oil prices, wages and the yen. These were conditional central-bank economic projections, not crowd win probabilities. The meeting forecast concerns a scheduled September policy decision; it is not a forecast of the basic lending rate or of the implementation date alone.',source_ids=[b['source_id']])]
 official=acquired(september,['September 18, 2026','by a 7-2 majority vote','around 1.25 percent','effective from September 24, 2026','raise the policy interest rate'])
 market=acquired(native,['"ticker":"KXCBDECISIONJAPAN-26SEP17-H25"','"result":"yes"','"status":"finalized"','"settlement_ts":"2026-09-18T03:46:44.509263Z"'])
 return admit(key,[a,b],claims,[official,market],'2026-09-18T00:00:00Z','The exact contract predicts a 25bp increase in the primary policy rate at the September monetary-policy meeting. It resolves on the announcement, not merely on a change in the separate basic lending rate. The official policy documents and exact finalized contract are reviewed together.','The July guideline was 1.0%. The September 18 decision raised the guideline to 1.25%, with implementation from September 24; the exact H25 contract finalized Yes on September 18. The announcement date is distinguished from the ticker’s September 17 meeting-start date and the later effective date.','Two dated primary BOJ releases establish the prior rate, vote/dissent and macroeconomic outlook before the forecast. The English outlook’s actual August 3 release is respected rather than backdated to its July title.',limits=['Official economic projections are background, not a numerical analyst probability.','The conservative exclusion bound is the September 18 announcement day; no exact first-public second is asserted.'],context_level='primary_policy_and_macro_context',label_evidence_kind='primary_document_and_native_settlement')

def ecb_rate():
 key='kalshi:KXCBDECISIONEU-26OCT29-H25'
 september='https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.mp260910~314e508016.en.html'
 october='https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.mp261029~9a493adf17.en.html'
 native='https://api.elections.kalshi.com/trade-api/v2/markets/KXCBDECISIONEU-26OCT29-H25'
 a=dated_document(september,['10 September 2026','raise the three key ECB interest rates by 25 basis points','2.50%, 2.65% and 2.90% respectively','with effect from 16 September 2026','headline inflation averaging 3.0% in 2026, 2.5% in 2027 and 2.1% in 2028','not pre-committing to a particular rate path'],'10 September 2026','2026-09-11T00:00:00Z','ECB dated monetary-policy release September 10, 2026, mp260910~314e508016')
 claims=[dict(text='On September 10, 2026 the ECB Governing Council raised its three key interest rates by 25 basis points. With effect from September 16, the deposit-facility, main-refinancing and marginal-lending rates were 2.50%, 2.65% and 2.90% respectively. These are the prior-meeting rates, not the outcome of the October meeting being forecast.',source_ids=[a['source_id']]),dict(text='The September release described Middle East conflict-related inflation pressure. Its staff baseline projected headline inflation of 3.0% in 2026, 2.5% in 2027 and 2.1% in 2028, with upside inflation risks and downside growth risks. The Council explicitly retained a data-dependent, meeting-by-meeting approach without pre-committing to a rate path. These conditional projections provide policy context rather than an analyst probability of the October decision.',source_ids=[a['source_id']])]
 official=acquired(october,['29 October 2026','keep the three key ECB interest rates unchanged','remain unchanged at 2.50%, 2.65% and 2.90% respectively'])
 market=acquired(native,['"ticker":"KXCBDECISIONEU-26OCT29-H25"','"result":"no"','"status":"finalized"','"settlement_ts":"2026-10-29T14:06:58.551095Z"'])
 return admit(key,[a],claims,[official,market],'2026-10-29T00:00:00Z','The exact contract asks for a 1–25 basis-point hike at the scheduled October ECB meeting; no change is outside the inclusive hike range. All three key rates being unchanged removes any ambiguity about which rate is primary.','The official October 29 decision kept all three rates unchanged at 2.50%, 2.65% and 2.90%. The exact H25 contract finalized No that day, agreeing with the dataset label.','The dated September policy release establishes prior rates, macro projections, conflict-related risks and the conditional decision framework before the October 11 forecast.',limits=['A dated release URL and publication line support availability; this is not a contemporaneous archive capture of the entire current HTML page. Only the dated article body is used, not current navigation or related links.','This verifies a market settlement against the official rate decision; it does not independently reconstruct historical order-book liquidity.'],context_level='primary_policy_and_macro_context',label_evidence_kind='primary_document_and_native_settlement')

if __name__=='__main__':
 japan_rate()
 ecb_rate()

