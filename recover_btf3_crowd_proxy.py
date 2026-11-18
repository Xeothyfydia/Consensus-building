"""Recover an archived numerical market proxy, never fabricate an expert consensus."""
import datetime as dt,hashlib,json,re
from pathlib import Path
from btf3_payloads import decode_payload
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
def walk(x):
 if isinstance(x,dict):
  if str(x.get('id'))=='1420730' and 'outcomePrices' in x:yield x
  for v in x.values():yield from walk(v)
 elif isinstance(x,list):
  for v in x:yield from walk(v)
def main():
 q=json.loads((OUT/'reading_queue.json').read_text());r=next(r for r in q if r['original_url']=='https://polymarket.com/event/bank-of-israel-decision-in-may');body=(ROOT/r['payload_file']).read_bytes()
 if hashlib.sha256(body).hexdigest()!=r['payload_sha256']:raise ValueError('Archive bytes changed')
 html=decode_payload(body,r.get('content_encoding')).decode();m=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',html,re.S)
 matches=list(walk(json.loads(m.group(1))))
 if len(matches)!=1:raise ValueError('Expected one exact market object')
 market=matches[0];names=market['outcomes'];prices=list(map(float,market['outcomePrices']));index=names.index('Yes');p=prices[index]
 if not 0<=p<=1 or abs(sum(prices)-1)>1e-6:raise ValueError('Invalid binary price')
 capture=dt.datetime.strptime(r['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
 updated=dt.datetime.fromisoformat(market['updatedAt'].replace('Z','+00:00'))
 if updated>capture:raise ValueError('Market updated after archived capture')
 proxy=dict(event_key=r['event_key'],source_url=r['original_url'],archive_url='https://web.archive.org/web/'+r['capture_timestamp']+'/'+r['original_url'],payload_sha256=r['payload_sha256'],capture_timestamp=r['capture_timestamp'],observed_no_later_than_utc=capture.isoformat(),market_id=market['id'],condition_id=market['conditionId'],market_question=market['question'],market_description=market['description'],probability=p,price_field='outcomePrices[Yes]',best_bid=market['bestBid'],best_ask=market['bestAsk'],last_trade_price=market['lastTradePrice'],price_interpretation='Displayed YES price, distinct from last trade; bidder/trader composition is unknown.',match_status='near_target_market_proxy_only',exact_target_match=False,expert_consensus=False,limits=['If the May decision is postponed or absent, fallback dates differ from the BTF July 1 fallback.','This is a May 3 observation, not contemporaneous May 16 consensus.','Market prices are not a survey of identified human expert analysts.','Historical API returned HTTP 403; this recovery uses a verified pre-cutoff page capture.'])
 (OUT/'verified_crowd_proxies.json').write_text(json.dumps([proxy],indent=2)+'\n');print('Archived displayed YES price:',p,'observed',capture.isoformat())
if __name__=='__main__':main()
