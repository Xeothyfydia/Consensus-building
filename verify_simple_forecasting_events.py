"""Release one-event verification reviews with source-byte and temporal checks.

Background is strictly available before the single forecast date. Outcome sources
are separately stored and may be read now; they can never become model inputs.
No analyst commentary or checkpoint series is required.
"""
import copy
import base64
import functools
import collections
import datetime as dt
import gzip
import hashlib
import json
import re
from pathlib import Path
import subprocess
import tempfile
import unicodedata
from btf3_payloads import decode_payload
from extract_lifecycle_reading_aids import decode_html
from extract_training_review_text import Text
from lifecycle_source_integrity import inspect_source

ROOT=Path(__file__).resolve().parent
BASE=ROOT/'training_data/simple_forecasting_v1'
OUT=BASE/'verification'
CACHE=ROOT/'work/simple_forecasting/verification_reading'

def digest(value):return hashlib.sha256(value).hexdigest()
def fingerprint(record):return digest(json.dumps(record,sort_keys=True,ensure_ascii=False).encode())
def stamp(value):
 d=dt.datetime.fromisoformat(value.replace('Z','+00:00'))
 return d.replace(tzinfo=dt.timezone.utc) if d.tzinfo is None else d

def rows(path):return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
@functools.lru_cache(maxsize=256)
def normalize(s):return ' '.join(''.join(c for c in s if unicodedata.category(c)!='Cf').split())

def read_source(proof):
 """Always derive readable text from hash-verified original bytes, not a paraphrase."""
 body=(ROOT/proof['payload_file']).read_bytes()
 if digest(body)!=proof['payload_sha256']:raise ValueError('Source byte hash mismatch')
 if body.startswith(b'%PDF'):
  if len(body)>40000000:raise ValueError('Official PDF exceeds verification byte cap')
 else:body=decode_payload(body)
 if proof.get('json_content_pointer'):
  text=json.loads(body)
  for key in proof['json_content_pointer']:text=text[int(key)] if isinstance(text,list) else text[key]
  if not isinstance(text,str):raise ValueError('JSON source pointer is not text')
 elif body.startswith(b'%PDF'):
  with tempfile.TemporaryDirectory(dir=ROOT/'work') as d:
   p=Path(d)/'document.pdf';p.write_bytes(body)
   result=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,check=True)
   text=result.stdout.decode('utf-8', errors='replace')
 else:
  parser=Text();parser.feed(decode_html(body));text='\n'.join(parser.parts)
 if len(text.strip())<80:raise ValueError('Insufficient source text')
 CACHE.mkdir(exist_ok=True,parents=True)
 (CACHE/(proof['payload_sha256']+'.txt')).write_text(text, encoding='utf-8')
 return text

def check_source(proof,cutoff=None):
 text=read_source(proof)
 for quote in proof['support_quotes']:
  if normalize(quote) not in normalize(text):raise ValueError('Source support quotation missing: '+quote[:80])
 if not proof.get('support_quotes'):raise ValueError('No specific source support')
 if cutoff is not None:
  if proof['availability_kind']=='archived_capture':
   original=dict(url=proof['source_url'],capture_timestamp=proof['capture_timestamp'],payload_sha256=proof['payload_sha256'])
   checked=inspect_source(original,cutoff)
   if checked['issues']:raise ValueError('Invalid archived background: '+str(checked['issues']))
   if checked['verified_payload_file']!=proof['payload_file']:raise ValueError('Archive file identity differs')
   available=dt.datetime.strptime(proof['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
  elif proof['availability_kind']=='cdx_bound_capture':
   metadata=(ROOT/proof['cdx_payload_file']).read_bytes()
   if digest(metadata)!=proof['cdx_payload_sha256']:raise ValueError('CDX metadata hash mismatch')
   doc=json.loads(metadata)
   if not isinstance(doc,list) or len(doc)<2:raise ValueError('Empty CDX evidence')
   records=[dict(zip(doc[0],r)) for r in doc[1:]]
   matches=[r for r in records if r.get('timestamp')==proof['capture_timestamp'] and r.get('original')==proof['source_url'] and r.get('statuscode')=='200']
   if len(matches)!=1:raise ValueError('CDX capture identity mismatch')
   expected=f"https://web.archive.org/web/{proof['capture_timestamp']}id_/{proof['source_url']}"
   if proof['archive_url']!=expected or proof['replay_final_url']!=expected:raise ValueError('Archive replay redirected or mismatched')
   payload=(ROOT/proof['payload_file']).read_bytes()
   archive_digest=base64.b32encode(hashlib.sha1(payload).digest()).decode().rstrip('=')
   if archive_digest!=matches[0].get('digest'):raise ValueError('CDX payload digest mismatch')
   available=dt.datetime.strptime(proof['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
  elif proof['availability_kind']=='pinned_git_snapshot':
   metadata=(ROOT/proof['commit_metadata_file']).read_bytes()
   if digest(metadata)!=proof['commit_metadata_sha256']:raise ValueError('Commit metadata hash mismatch')
   doc=json.loads(metadata);commits=doc if isinstance(doc,list) else [doc]
   commit=next((r for r in commits if r.get('sha')==proof['commit_sha']),None)
   if commit is None:raise ValueError('Pinned commit absent from source metadata')
   expected=f"https://github.com/{proof['repository']}/commit/{proof['commit_sha']}"
   if commit.get('html_url')!=expected:raise ValueError('Commit repository identity mismatch')
   prefix=f"https://raw.githubusercontent.com/{proof['repository']}/{proof['commit_sha']}/"
   if not proof['source_url'].startswith(prefix):raise ValueError('Source URL is not pinned to the verified commit')
   available=stamp(commit['commit']['committer']['date'])
  elif proof['availability_kind']=='pinned_wiki_revision':
   doc=json.loads((ROOT/proof['payload_file']).read_bytes())
   pages=doc['query']['pages']
   page=pages[str(proof['wiki_page_id'])];revision=page['revisions'][0]
   if page['title']!=proof['wiki_title'] or revision['revid']!=proof['wiki_revision_id']:raise ValueError('Historical wiki identity mismatch')
   language=proof.get('wiki_language','en')
   if language not in ('en','pt','fr') or not proof['source_url'].startswith(f'https://{language}.wikipedia.org/w/api.php?') or f"revids={proof['wiki_revision_id']}" not in proof['source_url']:raise ValueError('Unpinned wiki URL or language mismatch')
   available=stamp(revision['timestamp'])
  elif proof['availability_kind']=='versioned_public_document':
   # Version-specific public documents require explicit document-date text and stable version identity.
   if not proof.get('document_identity') or not proof.get('publication_date_quote'):raise ValueError('Unversioned mutable source cannot establish historical availability')
   if normalize(proof['publication_date_quote']) not in normalize(text):raise ValueError('Document publication date missing')
   available=stamp(proof['available_at_utc'])
  else:raise ValueError('Unsupported historical availability proof')
  if available>=stamp(cutoff):raise ValueError('Background is not before forecast time')
 return text

def metaculus_question(source, event_key):
 if not event_key.startswith('metaculus:'):
  raise ValueError('Metaculus evidence requires a Metaculus event')
 post_id=int(event_key.split(':',1)[1])
 if source['source_url']!=f'https://www.metaculus.com/questions/{post_id}/':
  raise ValueError('Metaculus URL identity mismatch')
 html=decode_payload((ROOT/source['payload_file']).read_bytes()).decode()
 matches={}
 for script in re.finditer(r'self\.__next_f\.push\((.*?)\)</script>',html):
  frame=json.loads(script[1])
  if len(frame)<2 or not isinstance(frame[1],str):
   continue
  for match in re.finditer(r'"question":(?=\{"id":)',frame[1]):
   question=json.JSONDecoder().raw_decode(frame[1][match.end():])[0]
   if question.get('post_id')==post_id:
    matches[json.dumps(question,sort_keys=True)]=question
 if len(matches)!=1:
  raise ValueError('Metaculus embedded question missing or ambiguous')
 return next(iter(matches.values()))

def native_outcome(review,forecast_cutoff=None):
 values=[]
 for source in review['outcome_sources']:
  if source['source_url'].startswith('https://www.metaculus.com/questions/'):
   question=metaculus_question(source,review['event_key'])
   if question.get('status')!='resolved' or question.get('type')!='binary' or question.get('resolution') not in ('yes','no'):
    raise ValueError('Metaculus question lacks a final binary settlement')
   if forecast_cutoff and stamp(question['actual_resolve_time'])<=stamp(forecast_cutoff):
    raise ValueError('Native settlement is not after forecast')
   values.append(int(question['resolution']=='yes'))
   continue
  native_host=source['source_url'].startswith(('https://api.elections.kalshi.com/','https://gamma-api.polymarket.com/','https://api.manifold.markets/v0/market/'))
  if not native_host:continue
  body=decode_payload((ROOT/source['payload_file']).read_bytes())
  doc=json.loads(body)
  if review['event_key'].startswith('kalshi:') and source['source_url'].startswith('https://api.elections.kalshi.com/'):
   market=doc['market']
   if market['ticker']!=review['event_key'].split(':',1)[1] or market.get('status')!='finalized' or market.get('result') not in ('yes','no'):raise ValueError('Native Kalshi identity/settlement mismatch')
   if forecast_cutoff and (not market.get('settlement_ts') or stamp(market['settlement_ts'])<=stamp(forecast_cutoff)):raise ValueError('Native settlement is not after forecast')
   values.append(int(market['result']=='yes'))
  elif review['event_key'].startswith('polymarket:') and source['source_url'].startswith('https://gamma-api.polymarket.com/'):
   ms=[m for m in doc if m.get('conditionId')==review['event_key'].split(':',1)[1]]
   if len(ms)!=1:raise ValueError('Native Polymarket condition mismatch')
   m=ms[0]
   if m.get('closed') is not True or m.get('umaResolutionStatus')!='resolved':raise ValueError('Native Polymarket not resolved')
   if forecast_cutoff and (not m.get('closedTime') or stamp(m['closedTime'])<=stamp(forecast_cutoff)):raise ValueError('Native settlement is not after forecast')
   outcomes=json.loads(m['outcomes']);prices=list(map(float,json.loads(m['outcomePrices'])))
   if set(outcomes)!={'Yes','No'} or sorted(prices)!=[0.0,1.0]:raise ValueError('Ambiguous native settlement vector')
   values.append(int(outcomes[prices.index(1.0)]=='Yes'))
  elif review['event_key'].startswith('manifold:') and source['source_url'].startswith('https://api.manifold.markets/v0/market/'):
   expected=review['event_key'].split(':',1)[1]
   if doc.get('id')!=expected or source['source_url']!='https://api.manifold.markets/v0/market/'+expected:raise ValueError('Native Manifold identity mismatch')
   if doc.get('outcomeType')!='BINARY' or doc.get('isResolved') is not True or doc.get('resolution') not in ('YES','NO'):raise ValueError('Native Manifold not a resolved binary settlement')
   resolved=doc.get('resolutionTime')
   if type(resolved) not in (int,float) or resolved<=0:raise ValueError('Native Manifold resolution timestamp missing')
   when=dt.datetime.fromtimestamp(resolved/1000,tz=dt.timezone.utc)
   if forecast_cutoff and when<=stamp(forecast_cutoff):raise ValueError('Native settlement is not after forecast')
   values.append(int(doc['resolution']=='YES'))
 if not values or set(values)!={review['label']}:raise ValueError('Native settlement disagrees with dataset label')
 return values[0]

def validate_review(review,original,audit):
 blocked_path=OUT/'blocked_events_DO_NOT_PROMPT.json'
 if blocked_path.exists():
  blocked=json.loads(blocked_path.read_text())
  if any(r['event_key']==review['event_key'] and r.get('status','').startswith('blocked_') for r in blocked):raise ValueError('Unresolved blocked review; reconcile recorded evidence before admission')
 if review['input_sha256']!=fingerprint(original):raise ValueError('Review bound to a different input')
 if review['criteria_sha256']!=digest(original['resolution_criteria'].encode()):raise ValueError('Question criteria changed')
 if review['label']!=audit['label']:raise ValueError('Dataset label disagreement requires separate quarantine')
 if stamp(original['forecast_as_of_utc'])>=stamp(review['forecast_stop_exclusive_utc']):raise ValueError('Forecast after decisive event bound')
 if not review.get('target_match_explanation') or not review.get('outcome_explanation'):raise ValueError('Missing event-specific resolution review')
 if not review.get('background_sufficiency_explanation') or not review.get('verified_background'):raise ValueError('Missing background review')
 if not review.get('background_sources') or not review.get('outcome_sources'):raise ValueError('Source evidence missing')
 for source in review['background_sources']:check_source(source,original['forecast_as_of_utc'])
 for source in review['outcome_sources']:check_source(source)
 evidence_kind=review.get('label_evidence_kind')
 if evidence_kind not in {'primary_document','native_platform_settlement','primary_document_and_native_settlement','credible_reporting'}:raise ValueError('Unsupported label evidence kind')
 if evidence_kind=='credible_reporting':
  from urllib.parse import urlparse
  if not any(phrase in normalize(original['resolution_criteria']).lower() for phrase in ('credible sources', 'consensus of credible media reports')):raise ValueError('Frozen criteria do not explicitly permit credible sources')
  hosts={urlparse(s['source_url']).hostname for s in review['outcome_sources']}
  if len(hosts)<2:raise ValueError('Credible reporting requires two distinct publisher hosts')
 if evidence_kind in ('native_platform_settlement','primary_document_and_native_settlement'):native_outcome(review,original['forecast_as_of_utc'])
 for source in review['outcome_sources']:
  if source['source_url'].startswith('https://www.metaculus.com/questions/') and review['event_key'].startswith('metaculus:') and evidence_kind=='native_platform_settlement':
   q=metaculus_question(source,review['event_key'])
   fine_print=q.get('fine_print','').strip()
   # These exact clarifications preserve the frozen frozen triggers for the named questions.
   reviewed_clarifications={
    'metaculus:39142':'b1a819133cd8fb7db68081d9d8c9469c17a0059d5b6db0250c69ab98feac56f8',
    'metaculus:44406':'71d7f42d3eac689c1d955eb373c9d7762e655c20f7dd702c2fb4202289647828',
    'metaculus:37523':'2b5b71bccb460c605bf20971c1b5c6acf574e759ec860aeb5da6135c5b2a228a',
    'metaculus:43304':'041cedcd4b9780edc5c4e09c3a6292289cf95862ab0bcb7e8a5a7fbd6fa5492c',
   }
   reviewed_clarification=digest(q.get('fine_print','').encode())==reviewed_clarifications.get(review['event_key'])
   expected_criteria=q['resolution_criteria']
   if audit.get('dataset')=='ForecastBench uploaded CSV' and fine_print:
    expected_criteria+='\n\nFine print:\n'+fine_print
    reviewed_clarification=True
   if normalize(q['title'])!=normalize(original['question']) or normalize(expected_criteria)!=normalize(original['resolution_criteria']) or (fine_print and not reviewed_clarification):
    raise ValueError('Metaculus operative rules require reconciliation')
   observed=stamp(original['crowd_observed_at_utc']).timestamp()
   if audit.get('dataset')=='ForecastBench':
    # ForecastBench labels these values by UTC date and samples the end of that day.
    day_end=stamp(original['crowd_observed_at_utc'])+dt.timedelta(days=1,microseconds=-1)
    if day_end>=stamp(original['forecast_as_of_utc']):
     raise ValueError('ForecastBench daily crowd value is not before forecast')
    observed=day_end.timestamp()
   history=q['aggregations'][q['default_aggregation_method']]['history']
   centers=[x['centers'] for x in history if x['start_time']<=observed and (x['end_time'] is None or observed<x['end_time'])]
   if centers!=[[original['crowd_probability']]]:
    raise ValueError('Metaculus crowd observation does not match')
 if audit.get('dataset')=='BTF-3':
  crowd=audit['crowd_history']
  check_source(crowd)
  market_source=next(s for s in review['outcome_sources'] if s['source_url'].startswith('https://gamma-api.polymarket.com/markets?condition_ids='))
  market=next(m for m in json.loads(decode_payload((ROOT/market_source['payload_file']).read_bytes())) if m['conditionId']==original['event_key'].split(':',1)[1])
  token=json.loads(market['clobTokenIds'])[json.loads(market['outcomes']).index('Yes')]
  from urllib.parse import urlparse,parse_qs
  url=urlparse(crowd['source_url'])
  if (url.scheme,url.netloc,url.path)!=('https','clob.polymarket.com','/prices-history') or parse_qs(url.query).get('market')!=[token]:
   raise ValueError('Crowd history is not bound to the matching Yes contract')
  cutoff=stamp(original['forecast_as_of_utc']).timestamp()
  history=json.loads(decode_payload((ROOT/crowd['payload_file']).read_bytes()))['history']
  latest=max((p for p in history if p['t']<=cutoff),key=lambda p:p['t'],default=None)
  if latest is None or latest['t']!=stamp(original['crowd_observed_at_utc']).timestamp() or latest['p']!=original['crowd_probability']:
   raise ValueError('BTF-3 crowd history does not match the forecast input')
 if review['event_key']=='metaculus:44547':
  from verify_senate_rollcall_absence import verify_rollcall_sources
  if verify_rollcall_sources(review['outcome_sources'])!=review['label']:raise ValueError('Official roll-call computation disagrees with dataset label')
 if not review.get('background_claims'):raise ValueError('Background claims must have source support')
 expected_background='\n\n'.join(c['text']+' ['+', '.join(c['source_ids'])+']' for c in review['background_claims'])
 if review['verified_background']!=expected_background:raise ValueError('Background differs from the reviewed supported claims')
 indexed={s['source_id']:s for s in review['background_sources']}
 for claim in review['background_claims']:
  if not claim.get('text') or not claim.get('source_ids') or any(s not in indexed for s in claim['source_ids']):raise ValueError('Unbound background claim')
 if review.get('criteria_erratum'):
  erratum=review['criteria_erratum']
  if erratum['kind']=='us_house_2026_calendar_typo':
   old='The midterm elections will take place on November 4, 2026.'
   new='The midterm elections will take place on November 3, 2026.'
   if old not in original['resolution_criteria'] or erratum['corrected_resolution_criteria']!=original['resolution_criteria'].replace(old,new):raise ValueError('Criteria correction exceeds the reviewed date typo')
   import calendar
   first_monday=next(d for d in range(1,8) if dt.date(2026,11,d).weekday()==calendar.MONDAY)
   if first_monday+1!=3:raise ValueError('Election calendar calculation failed')
   for source in erratum['supporting_sources']:check_source(source)
  elif erratum['kind']=='quebec_2026_descriptive_chamber_size':
   permitted={'Will Parti Québécois win the most seats in the 2026 Quebec general election?','Will Coalition Avenir Québec win the most seats in the 2026 Quebec general election?','Will Parti libéral du Québec win the most seats in the 2026 Quebec general election?'}
   old='Parliamentary elections to elect all 125 seats of the National Assembly of Quebec'
   new='Parliamentary elections to elect all 127 seats of the National Assembly of Quebec'
   if original['question'] not in permitted or original['resolution_criteria'].count(old)!=1 or erratum['corrected_resolution_criteria']!=original['resolution_criteria'].replace(old,new):raise ValueError('Criteria correction exceeds reviewed Quebec descriptive seat count')
   if len(erratum.get('supporting_sources',[]))<2:raise ValueError('Quebec correction requires primary and pinned historical evidence')
   for source in erratum['supporting_sources']:check_source(source,original['forecast_as_of_utc'])
  else:raise ValueError('Unreviewed criteria modification')
 if review.get('status')!='verified_training_ready':raise ValueError('Event not approved')
 return True

def validate_exclusion(record,original):
 if record.get('input_sha256')!=fingerprint(original) or record.get('criteria_sha256')!=digest(original['resolution_criteria'].encode()):raise ValueError('Exclusion bound to a different input')
 if not record.get('explanation') or not record.get('evidence_sources'):raise ValueError('Exclusion requires reviewed evidence')
 if record.get('status')=='excluded_missing_successor_rule':
  if original['event_key']!='kalshi:KXISRAELKNESSET-26-BEN' or 'party, coalition, or alliance' not in original['resolution_criteria']:
   raise ValueError('Successor-rule exclusion applies only to the reviewed Bennett question')
  background,platform=record['evidence_sources']
  check_source(background,original['forecast_as_of_utc'])
  check_source(platform)
  expected='https://api.elections.kalshi.com/trade-api/v2/events/KXISRAELKNESSET-26'
  if platform['source_url']!=expected:raise ValueError('Successor-rule event URL mismatch')
  event=json.loads(decode_payload((ROOT/platform['payload_file']).read_bytes()))
  names={m['ticker']:m['yes_sub_title'] for m in event['markets']}
  terms=event['event']['product_metadata']['important_info']['markdown']
  if event['event']['event_ticker']!='KXISRAELKNESSET-26' or names.get('KXISRAELKNESSET-26-BEN')!='Bennett 2026' or names.get('KXISRAELKNESSET-26-TOGE')!='Together' or 'ceases to contest the election as a separate party, it resolves to No' not in terms:
   raise ValueError('Native event does not confirm separate successor option and rule')
  return True
 if record.get('status')=='excluded_inconsistent_question_and_rules':
  rules=original['resolution_criteria']
  brazil_mismatch=(original['question']=='Will Renan Santos win the first round of the 2026 Brazilian presidential election?' and 'margin of victory' in rules and 'higher range bracket' in rules)
  texas_mismatch=(original['question']=='Will Julie Johnson be the Democratic nominee for TX-33?' and 'TX-233 congressional district seat' in rules)
  if not (brazil_mismatch or texas_mismatch):raise ValueError('Inconsistent-target exclusion not reviewed for this question')
  for source in record['evidence_sources']:
   check_source(source)
   if not source['source_url'].startswith('https://gamma-api.polymarket.com/markets?condition_ids='+original['event_key'].split(':',1)[1]+'&'):raise ValueError('Exclusion native identity mismatch')
   doc=json.loads(decode_payload((ROOT/source['payload_file']).read_bytes()))
   matches=[m for m in doc if m.get('conditionId')==original['event_key'].split(':',1)[1]]
   if len(matches)!=1 or normalize(matches[0]['question'])!=normalize(original['question']) or normalize(matches[0]['description'])!=normalize(original['resolution_criteria']):raise ValueError('Native evidence does not confirm frozen target inconsistency')
  return True
 if record.get('status')=='excluded_superseded_nomination_process':
  ticker='KXLAPRIMARY-05D26-JFLE'
  if original['event_key']!=f'kalshi:{ticker}' or 'wins the nomination for the Democratic Party' not in original['resolution_criteria']:raise ValueError('Superseded nomination exclusion not reviewed for this question')
  official,native=record['evidence_sources']
  if official['source_url']!='https://www.sos.la.gov/news-events/november-3-election-qualifying-reminders':raise ValueError('Election authority identity mismatch')
  check_source(official,original['forecast_as_of_utc'])
  if 'Representative is not considered a closed party office' not in read_source(official):raise ValueError('Open-primary change missing')
  if native['source_url']!=f'https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}':raise ValueError('Exclusion native identity mismatch')
  check_source(native)
  market=json.loads(decode_payload((ROOT/native['payload_file']).read_bytes()))['market']
  expected=normalize(market['rules_primary']+' Outcome verified from Democratic Party of Louisiana (https://louisianadems.org).')
  if market['ticker']!=ticker or market['status']!='finalized' or market['result']!='no' or expected!=normalize(original['resolution_criteria']):raise ValueError('Native evidence does not confirm superseded nomination target')
  return True
 if record.get('status')=='excluded_undefined_resolution_horizon':
  if original['event_key']!='manifold:dUzApqSQdN' or 'Resolution requires a meaningful act of disarmament from Hamas as an organization' not in original['resolution_criteria']:raise ValueError('Undefined-horizon exclusion not reviewed for this question')
  for source in record['evidence_sources']:
   check_source(source)
   if source['source_url']!='https://api.manifold.markets/v0/market/dUzApqSQdN':raise ValueError('Exclusion native identity mismatch')
   doc=json.loads(decode_payload((ROOT/source['payload_file']).read_bytes()))
   if doc.get('id')!='dUzApqSQdN' or doc.get('isResolved') is not True or doc.get('resolution')!='NO' or normalize(doc.get('question',''))!=normalize(original['question']) or normalize(doc.get('textDescription',''))!=normalize(original['resolution_criteria']):raise ValueError('Native evidence does not confirm undefined-horizon record')
  return True
 if record.get('status')!='excluded_temporal_leakage':raise ValueError('Unreviewed exclusion reason')
 for source in record['evidence_sources']:
  check_source(source,original['forecast_as_of_utc'])
  if original['event_key'] in {'manifold:lUSdpt96lp','manifold:NNlsyzOsns'} and source['availability_kind']=='versioned_public_document':
   if stamp(source['available_at_utc'])>stamp(record['outcome_publicly_known_by_utc']):raise ValueError('Exclusion evidence postdates claimed public knowledge')
   continue
  if source['availability_kind']!='pinned_wiki_revision':raise ValueError('Exclusion timestamp type not reviewed')
  doc=json.loads((ROOT/source['payload_file']).read_bytes())
  revision=doc['query']['pages'][str(source['wiki_page_id'])]['revisions'][0]
  if stamp(revision['timestamp'])>stamp(record['outcome_publicly_known_by_utc']):raise ValueError('Exclusion evidence postdates claimed public knowledge')
 if stamp(record['outcome_publicly_known_by_utc'])>=stamp(original['forecast_as_of_utc']):raise ValueError('Outcome not known before forecast')
 return True

def candidate_records():
 inputs={r['event_key']:r for r in rows(BASE/'event_inputs.jsonl')}
 audits={r['event_key']:r for r in rows(BASE/'provenance_and_labels_DO_NOT_PROMPT.jsonl')}
 supplemental=OUT/'btf3_candidates_DO_NOT_PROMPT.jsonl'
 if supplemental.exists():
  for entry in rows(supplemental):
   original,audit=entry['input'],entry['audit']
   key=original['event_key']
   if key in inputs or key in audits or audit['event_key']!=key:
    raise ValueError('Duplicate or mismatched BTF-3 candidate identity')
   inputs[key]=original
   audits[key]=audit
 return inputs,audits

def build():
 OUT.mkdir(exist_ok=True)
 inputs,audits=candidate_records()
 policy=json.loads((OUT/'POLICY.json').read_text())
 split_overrides=policy.get('split_overrides_by_family', {})
 family_splits=collections.defaultdict(set)
 for audit in audits.values():
  family=audit['family']
  family_splits[family].add(split_overrides.get(family, audit['split']))
 if split_overrides.keys()-family_splits.keys() or any(
     len(splits)!=1 or splits-{'train','validation','test'} for splits in family_splits.values()
 ):
  raise ValueError('Invalid or overlapping family split assignments')
 reviews=json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text()) if (OUT/'event_reviews_DO_NOT_PROMPT.json').exists() else []
 excluded_path=OUT/'excluded_events_DO_NOT_PROMPT.json'
 exclusions=json.loads(excluded_path.read_text()) if excluded_path.exists() else []
 excluded=set()
 for record in exclusions:
  key=record['event_key']
  if key in excluded:raise ValueError('Duplicate excluded event')
  validate_exclusion(record,inputs[key]);excluded.add(key)
 if excluded & {r['event_key'] for r in reviews}:raise ValueError('Excluded event cannot be approved')
 approved=[];results=[];done=set()
 for review in reviews:
  key=review['event_key']
  if key in done:raise ValueError('Duplicate review')
  done.add(key)
  try:
   original=inputs[key];audit=audits[key];validate_review(review,original,audit)
   new=copy.deepcopy(original);new['event_details']=review['verified_background']
   if review.get('criteria_erratum'):new['resolution_criteria']=review['criteria_erratum']['corrected_resolution_criteria']
   new['background_sources']=[dict(source_id=s['source_id'],url=s.get('archive_url',s['source_url'])) for s in review['background_sources']]
   approved.append(dict(event_key=key,family=audit['family'],split=split_overrides.get(audit['family'], audit['split']),input=new,label=audit['label'],crowd_probability=original['crowd_probability']))
   results.append(dict(event_key=key,status='verified_training_ready',issues=[],review_sha256=fingerprint(review),background_sources=len(review['background_sources']),outcome_sources=len(review['outcome_sources']),criteria_erratum_applied=bool(review.get('criteria_erratum')),context_coverage_level=review.get('context_coverage_level','event_specific_context'),label_evidence_kind=review.get('label_evidence_kind','primary_document')))
  except (ValueError,OSError,KeyError,subprocess.CalledProcessError) as e:
   results.append(dict(event_key=key,status='verification_failed',issues=[str(e)]))
 for fold in ('train','validation','test'):
  (OUT/(fold+'.jsonl')).write_text(''.join(json.dumps({k:v for k,v in r.items() if k!='split'},ensure_ascii=False)+'\n' for r in approved if r['split']==fold))
 (OUT/'approved_training_export.jsonl').write_bytes((OUT/'train.jsonl').read_bytes())
 (OUT/'event_inputs.jsonl').write_text(''.join(json.dumps(r['input'],ensure_ascii=False)+'\n' for r in approved))
 (OUT/'verification_results_DO_NOT_PROMPT.json').write_text(json.dumps(results,indent=2)+'\n')
 pending=[dict(event_key=k,question=r['question'],forecast_as_of_utc=r['forecast_as_of_utc'],background_missing=r['event_details'] is None,status='pending_individual_verification') for k,r in inputs.items() if k not in {a['event_key'] for a in approved} | excluded]
 (OUT/'pending_events_REVIEW_ONLY.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in pending))
 policy=json.loads((OUT/'POLICY.json').read_text())
 summary=dict(excluded_questions=len(excluded),training_paused=policy.get('training_paused',False),split_families={f:len({r['family'] for r in approved if r['split']==f}) for f in ('train','validation','test')},criteria_errata_applied=sum(r.get('criteria_erratum_applied',False) for r in results),context_coverage_levels=dict(collections.Counter(r.get('context_coverage_level') for r in results if r['status']=='verified_training_ready')),label_evidence_kinds=dict(collections.Counter(r.get('label_evidence_kind') for r in results if r['status']=='verified_training_ready')),status='EVENT_BY_EVENT_VERIFICATION_IN_PROGRESS',provider_labelled_candidate_questions=len(inputs),verified_ready_questions=len(approved),pending_questions=len(pending),failed_reviews=sum(r['status']=='verification_failed' for r in results),verified_ready_families=len({r['family'] for r in approved}),split_records={f:sum(r['split']==f for r in approved) for f in ('train','validation','test')},minimum_starter_size_met=len(approved)>=100,training_smoke_test_data_ready=len(approved)>=100,training_launch_ready=False,evaluation_ready=False,evaluation_limitation='The held-out family count and concentration of election questions limit comparative accuracy claims.',minimum_starter_questions=100,background_cutoff='before the single forecast date, not merely before resolution',checkpoints_required=False,analyst_reasoning_required=False,training_started=False,new_model_calls=0,inference_spend_usd=0)
 (OUT/'STATUS.json').write_text(json.dumps(summary,indent=2)+'\n')
 lines=['# Individually verified event subset','',f"{len(approved)} questions verified; {len(excluded)} excluded after review; {len(pending)} still pending. The {len(inputs)}-question provider-labelled edition remains a candidate inventory, not a claim that every event has passed this review.",'','Each admitted event has a reviewed outcome source, exact settlement-criteria mapping, a conservative decisive-event bound, and source-supported factual background available before its single forecast date. Source bodies are hash-checked and quoted locators are checked against text freshly extracted from those bytes. Forecast inputs contain only background source links, never outcome links or resolution explanations. No checkpoint series or expert-reasoning target is required.','', 'AI-curator verification is not independent human certification. Archived captures prove historical availability; version-specific public documents may also qualify with explicit publication/version evidence. Current pages containing old event dates alone are insufficient for forecast background.','', 'Training is paused. Any later training should use only this folder’s `train.jsonl`; family assignments follow the candidate corpus with whole-family overrides in POLICY.json. The minimum starter size and split counts are reported in STATUS.json. A count-qualified subset can support an initial training smoke test; the held-out family count still limits the strength of accuracy comparisons.','', '| Event | Result |','|---|---|']
 lines[6:6]=['Historical governor context uses a raw Wikipedia revision published April 10, 2026. Names, parties and dates are extracted from literal frozen wikitext, not rendered templates or current Wikidata. Revision identity, timestamp and bytes are checked. This is a secondary historical roster, not an independently audited official biography.','','Documented calendar errata correct only the descriptive November 4 → November 3 sentence for the named 2026 House election, using 2 U.S.C. §7 and calendar arithmetic. The frozen original remains unchanged. Other rule differences stop review.','',f"Context coverage: {summary['context_coverage_levels']}. Resolution evidence: {summary['label_evidence_kinds']}. Minimal incumbency or map/vacancy context is not a complete campaign dossier.",'', 'For California, prior-year official voter/certification documents establish the map-change context; their dated, fixed editions are the availability evidence, rather than a claim of a separately recovered Wayback capture.','']
 lines += [f"| {r['event_key']} | {r['status']} |" for r in results+exclusions]
 lines[6:6]=['Historical Wikipedia revisions may be English, Portuguese or French; the language/host, revision identity, timestamp and exact raw text are bound together. Only pinned oldid citations enter inputs. Current titles of moved pages and later outcomes stay in the audit. French-language evidence currently supports a blocked-case audit, not an approved French-primary forecast.','', 'Resolution evidence grades remain distinct: primary document, native platform settlement, both, or credible reporting. Reporting-only admission requires that the frozen criteria explicitly accept credible sources and at least two publication hosts are reviewed. Different hosts do not establish statistical source independence; exact-count disagreements may support only a robust binary threshold, never an invented precise count.','', 'The McConnell fixed-window roll-call label is recomputed from the complete official index and every selected vote XML on every export. Exact official XML snapshots are retained in official_rollcall_snapshots_DO_NOT_PROMPT for reproduction without the changing live register. Missing records, wrong member/session/date identity, unknown vote categories or a qualifying vote cannot silently support a No label. These outcome snapshots never enter forecast inputs.','']
 (OUT/'README.md').write_text('\n'.join(lines)+'\n')
 registry_path=ROOT/'training_data/ACTIVE_CORPUS.json';registry=json.loads(registry_path.read_text())
 registry['status']=summary['status'];registry['event_verification_policy']='simple_forecasting_v1/verification/POLICY.json'
 prefix='simple_forecasting_v1/verification/'
 registry['active_dataset'].update(directory='simple_forecasting_v1/verification',active_questions=prefix+'event_inputs.jsonl',input_candidate_file='simple_forecasting_v1/event_inputs.jsonl',approved_export=prefix+'approved_training_export.jsonl',status_file=prefix+'STATUS.json',readiness_report=prefix+'README.md',active_events=len(approved),event_families=summary['verified_ready_families'],approved_training_records=summary['split_records']['train'],validation_file=prefix+'validation.jsonl',test_file=prefix+'test.jsonl')
 registry_path.write_text(json.dumps(registry,indent=2)+'\n')
 print(json.dumps(summary));return summary

if __name__=='__main__':build()
