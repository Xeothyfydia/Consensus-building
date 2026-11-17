"""Public read-only platform history. Historical API reports are not archive proofs."""
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data/acquisition'
RAW=ROOT/'work/platform_raw'


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')


def fetch(url,name):
    meta={'request_url':url,'retrieved_at':dt.datetime.now(dt.timezone.utc).isoformat()}
    try:
        with urllib.request.urlopen(url,timeout=30) as response:
            body=response.read(16*1024*1024)
            meta.update(http_status=response.status,payload_sha256=hashlib.sha256(body).hexdigest())
            RAW.mkdir(parents=True,exist_ok=True)
            (RAW/(name+'.json')).write_bytes(body)
            return json.loads(body),meta
    except urllib.error.HTTPError as exc:
        meta.update(http_status=exc.code,error='HTTPError')
    except Exception as exc:
        meta.update(http_status=None,error=type(exc).__name__)
    return None,meta


def valid_probability(value):
    return type(value) in (int,float) and math.isfinite(value) and 0<=value<=1


def safe_candles(rows,cutoff):
    return [r for r in rows if type(r.get('end_period_ts')) is int and r['end_period_ts']<cutoff]


def safe_trade(row,cutoff_ms):
    created=row.get('createdTime')
    if type(created) not in (int,float) or created>=cutoff_ms:
        return False
    if row.get('limitProb') is not None or row.get('isRedemption') or not row.get('amount'):
        return False
    for key in ('updatedTime','lastUpdatedTime'):
        if row.get(key) is not None and row[key]>=cutoff_ms:
            return False
    if any(f.get('timestamp',cutoff_ms)>=cutoff_ms for f in row.get('fills',[])):
        return False
    return valid_probability(row.get('probAfter'))


def text_content(node):
    if isinstance(node,dict):
        own=node.get('text','') if node.get('type')=='text' else ''
        return ' '.join([own]+[text_content(x) for x in node.get('content',[])])
    return ''


def comment_record(row,cutoff_ms):
    created=row.get('createdTime')
    if type(created) not in (int,float) or created>=cutoff_ms or row.get('deleted') or row.get('isDeleted'):
        return None
    edits=[row[k] for k in ('editedTime','updatedTime','lastUpdatedTime') if type(row.get(k)) in (int,float)]
    text=' '.join(text_content(row.get('content',{})).split())
    if not text:
        return None
    return {'comment_id':row['id'],'created_time_ms':created,'reported_edit_times_ms':edits,
            'author_username':row.get('userUsername'),'expertise_verified':False,
            'excerpt':' '.join(text.split()[:25]),'full_text_sha256':hashlib.sha256(text.encode()).hexdigest(),
            'historical_eligibility':('excluded_post_cutoff_edit' if any(t>=cutoff_ms for t in edits)
                                      else 'unverified_historical_text_current_API_copy'),
            'eligible_for_model':False,'reasoning_review_pending':True}


def get_kalshi(cutoff_iso):
    cutoff=int(dt.datetime.fromisoformat(cutoff_iso).timestamp())
    params=urllib.parse.urlencode({'start_ts':cutoff-7*86400,'end_ts':cutoff-1,'period_interval':60})
    url='https://api.elections.kalshi.com/trade-api/v2/series/CONTROLS/markets/CONTROLS-2026-D/candlesticks?'+params
    obj,meta=fetch(url,'kalshi_senate_candles')
    if obj is None and meta.get('http_status')==404:
        url='https://api.elections.kalshi.com/trade-api/v2/historical/markets/CONTROLS-2026-D/candlesticks?'+params
        obj,meta=fetch(url,'kalshi_senate_historical_candles')
    rows=safe_candles((obj or {}).get('candlesticks',[]),cutoff)
    rows.sort(key=lambda r:r['end_period_ts'])
    observed=[]
    for row in rows:
        raw=row.get('price',{}).get('close_dollars',row.get('price',{}).get('close'))
        try:value=float(raw)
        except (TypeError,ValueError):continue
        if valid_probability(value):observed.append((row['end_period_ts'],value))
    return {'event_id':'CONTROLS-2026-D','native_question_match':'exact_ticker',
            'forecast_cutoff_utc':cutoff_iso,'provenance':meta,'bar_interval_minutes':60,
            'candles':rows,'latest_reported_trade_price':({'timestamp_utc':dt.datetime.fromtimestamp(observed[-1][0],dt.timezone.utc).isoformat(),
            'yes_contract_price_dollars':observed[-1][1]} if observed else None),
            'evidence_class':'provider_reported_historical_market_data_not_independent_expert_probability',
            'eligible_for_strict_archive_corpus':False,
            'limitations':['Retrieved after the event; pre-cutoff timestamps are provider-reported, not an independently captured pre-cutoff response.',
                          'A trade price is not automatically a calibrated probability; the series contains no analyst reasoning.']}


def get_manifold(eid,market_id,cutoff_iso):
    cutoff=int(dt.datetime.fromisoformat(cutoff_iso).timestamp()*1000)
    market,mmeta=fetch('https://api.manifold.markets/v0/market/'+market_id,market_id+'_metadata')
    query={'contractId':market_id,'limit':1000,'beforeTime':cutoff,'order':'desc'}
    bets,bmeta=fetch('https://api.manifold.markets/v0/bets?'+urllib.parse.urlencode(query),market_id+'_bets')
    eligible=[b for b in (bets or []) if safe_trade(b,cutoff)]
    eligible.sort(key=lambda b:b['createdTime'])
    comments=[]
    pages=[]
    # At most 3,000 comments. Bounded and explicitly incomplete if pagination ends early.
    complete=False
    for page in range(3):
        q=urllib.parse.urlencode({'contractId':market_id,'limit':1000,'page':page})
        raw,meta=fetch('https://api.manifold.markets/v0/comments?'+q,market_id+'_comments_'+str(page))
        pages.append(meta)
        if raw is None:break
        comments.extend(c for r in raw if (c:=comment_record(r,cutoff)) is not None)
        if len(raw)<1000:
            complete=True
            break
        time.sleep(0.25)
    return {'benchmark_event_id':eid,'market_id':market_id,'market_url':(market or {}).get('url'),
      'question_as_currently_returned':(market or {}).get('question'),
      'rules_as_currently_returned':(market or {}).get('textDescription'),
      'rules_historical_version_verified':False,'forecast_cutoff_utc':cutoff_iso,
      'native_question_match':'related_market_requires_rule_review_do_not_substitute',
      'provenance':{'market':mmeta,'bets':bmeta,'comment_pages':pages},
      'bet_page_count':len(bets or []),'bet_page_is_complete_history':len(bets or [])<1000,
      'strict_time_filtered_nonlimit_trade_count':len(eligible),
      'latest_filtered_trade':({k:eligible[-1].get(k) for k in ['id','createdTime','updatedTime','probBefore','probAfter']} if eligible else None),
      'pre_cutoff_comment_candidates':comments,'comment_pagination_complete':complete,
      'eligible_for_strict_archive_corpus':False,
      'limitations':['Current market probability, settlement fields, likes and current trader positions were excluded.',
       'Comments may have been edited; creation time alone does not authenticate old wording.',
       'The price of this related market is not automatically the complement or equivalent of the benchmark market.',
       'Current rules require an independent historical version check.']}


def recover_question_versions():
    workset=json.loads((DATA/'workset.json').read_text())['events']
    rounds=sorted(set(e['forecast_cutoff_utc'][:10] for e in workset))
    records=[]
    for date in rounds:
        path='datasets/question_sets/'+date+'-llm.json'
        q=urllib.parse.urlencode({'path':path,'until':date+'T23:59:59Z','per_page':1})
        commits,meta=fetch('https://api.github.com/repos/forecastingresearch/forecastbench-datasets/commits?'+q,'question_commits_'+date)
        row={'round':date,'lookup':meta,'question_definition_is_not_news_evidence':True}
        if commits:
            commit=commits[0]
            url='https://raw.githubusercontent.com/forecastingresearch/forecastbench-datasets/'+commit['sha']+'/'+path
            obj,smeta=fetch(url,'original_question_set_'+date)
            row.update(commit_sha=commit['sha'],commit_timestamp=commit['commit']['committer']['date'],source_url=url,source_response=smeta,
                pre_midnight_cutoff_publication_verified=commit['commit']['committer']['date']<date+'T00:00:00Z')
            if obj:
                ids={e['id'] for e in workset if e['forecast_cutoff_utc'].startswith(date)}
                row['selected_question_versions']=[q for q in obj['questions'] if str(q['id']) in ids]
        records.append(row)
    return records


def main():
    events={e['id']:e for e in json.loads((DATA/'workset.json').read_text())['events']}
    save(DATA/'kalshi_senate_history.json',get_kalshi(events['CONTROLS-2026-D']['forecast_cutoff_utc']))
    mappings=[('CONTROLS-2026-D','BpoEJNtlQoDBpfjBmK0y'),('40695','c6hcQCtzZN')]
    markets=[]
    for eid,market in mappings:
        markets.append(get_manifold(eid,market,events[eid]['forecast_cutoff_utc']))
        save(DATA/'manifold_history_candidates.json',markets)
        print(eid,'pre-cutoff comment candidates',len(markets[-1]['pre_cutoff_comment_candidates']),flush=True)
    save(DATA/'original_question_versions.json',recover_question_versions())
    save(DATA/'metaculus_access.json',{'checked_on':'2026-11-17','sample_requests':[
         {'url':'https://www.metaculus.com/api/posts/24819/','http_status':403},
         {'url':'https://www.metaculus.com/api/comments/?post=24819','http_status':403},
         {'url':'https://www.metaculus.com/api2/questions/24819/','http_status':403}],
         'remaining_selected_questions':'Not queried again after shared access failure; histories and comments not recovered.',
         'documentation':'https://www.metaculus.com/api/','no_bypass_attempted':True})
    print('Native history acquisition saved; strict archive readiness unchanged.')


if __name__=='__main__':
    main()
