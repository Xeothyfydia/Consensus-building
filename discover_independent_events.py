"""Expand research candidates from pinned ForecastBench files, without outcome labels.
Does not change partitions, active training exports, or permit generation.
"""
import concurrent.futures
import datetime as dt
import hashlib
import json
import re
import urllib.parse
from pathlib import Path
from build_training_inventory import fetch
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'
OUT=DATA/'expansion'
# Curated on question topic and evidence feasibility, never forecast success/outcome.
SPECS=[
('36871','stablecoin-capitalization','finance','USDT/USDC cap; distinguish circulating supply and intraday crossing.','stablecoin|usdt|usdc'),
('40938','california-climate-disclosures','regulation','Both laws, operative provisions and court injunctions must match exact criteria.','sb 253|sb 261|emissions reporting'),
('41090','world-cup-2026','sport','One representative only; tournament markets share outcomes.','world cup|fifa'),
('41804','nobel-peace-2026','international-affairs','Award announcement, not nomination or shortlist.','nobel peace'),
('42559','new-england-measles-conventions','public-health','Cancellation must be caused by measles for specified conventions.','measles|new england comic|new england conventions'),
('22310','brazil-election-2026','foreign-election','Final presidential result; primary nomination and runoff are related.','brazil.*president|bolsonaro|lula'),
('37137','us-cannabis-banking-law','legislation','Enactment, not introduction or passage by one chamber.','marijuana|cannabis|safe banking'),
('43360','uk-threat-level','security','Official national level and correct territorial scope.','threat level'),
('43461','hondius-hantavirus','public-health','Non-passenger case definition; contacts are not infections.','hantavirus|hondius'),
('43435','papal-travel','international-affairs','Completed visit outside Spain, not announced itinerary.','pope|papal'),
('43491','bosnia-high-representative','foreign-politics','Official assumption of office, not proposed successor.','bosnia|high representative'),
('43496','haiti-election','foreign-election','Election actually held, not scheduled or announced.','haiti'),
('43505','philippines-duterte-impeachment','foreign-politics','Senate removal, not House impeachment or legal motions.','duterte|philippin'),
('43501','instructure-cyberincident','technology','Another qualifying hack; distinguish follow-up disclosure of the first incident.','instructure|canvas.*hack'),
('43525','openai-browser-release','technology','Public Windows release; separate from IPO filing family but cross-family corporate risk remains.','atlas browser|chatgpt.*browser'),
('43682','monsanto-durnell-litigation','law','Exact judgment and benchmark disposition rules; short initial lead.','monsanto|durnell'),
('43707','taiwan-blockade','security','Exercises versus qualifying blockade/quarantine under stated rules.','taiwan|blockade.*china'),
('43637','alberta-independence','foreign-politics','Referendum held and passes; no-vote/cancellation handling needs review.','alberta.*independen'),
('43822','iceland-eu-referendum','foreign-politics','Resumption of talks is distinct from accession itself.','iceland|icelandic'),
('43985','turkey-presidential-eligibility','foreign-politics','Legal permission, not intention or nomination.','erdo.an|turkish president|turkey.*election'),
('43992','global-temperature-july2026','climate','Copernicus series, monthly measurement window and release date.','warmest july|july 2026.*warm|copernicus'),
('44193','north-korea-nuclear-test','security','Nuclear detonation versus missile test; official detection evidence.','north korea.*nuclear|nuclear.*north korea'),
('44247','virgin-galactic-q2-filing','company-filings','Exact going-concern language in Q2 10-Q, not general financial weakness.','virgin galactic'),
('43844','zambia-election-2026','foreign-election','Vote-share denominator and official result; short forecast lead.','zambia|hichilema'),
('44512','albania-government','foreign-politics','Actual resignation and government/PM scope.','albania|edi rama'),
('44693','linux-desktop-share','technology','Named measurement provider and final monthly value, not all OS data.','linux.*market|desktop.*linux'),
('44553','nigeria-inflation','economics','Official series, rebasing and first threshold crossing date.','nigeria.*inflation'),
('44925','royal-mail-prices','company-policy','Announcement versus effective price date; very short market-close lead.','royal mail'),
]

# Scope updated by user: politics/current affairs; exclude sports, weather and product metrics.
SPECS=[r for r in SPECS if r[0] not in {'41090','43992','44693','43525','44247','36871'}]
SPECS += [('polymarket:0xe5acfef8707df2e25a99a6e4d9568d033fa063b006022f68375ab3bbcf376818', 'sweden-election-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'swedish|sweden'), ('polymarket:0x48ec3524f7a9cff57d242904dab60158a7df7c5d4e945d40b1335121c2a83e02', 'latvia-election-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'latvian|latvia'), ('polymarket:0x9b609d94cd0e303bf36f68a422a93f7dad9f58a2f8e4212eef51eed93480f323', 'quebec-election-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'qu.bec|quebec'), ('polymarket:0x010f3f24ab463669b4d3dee775864db64b2441f8fa7a34725765ff0d7c667ec8', 'vancouver-election-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'vancouver|ken sim'), ('polymarket:0xc4aaf626324e7fb7c855e5190336de1ecae44fcb77a3e13a962cff0420478827', 'ontario-municipal-elections-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'ottawa|hamilton.*mayor'), ('polymarket:0xfa1c2ce545ca2403426e16d6385c8ef19172a0f1bc7fc7806069bd785f2c7c62', 'ontario-municipal-elections-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'ottawa|hamilton.*mayor'), ('polymarket:0xda4a7d85a3c1abaf52bb4dd561d45c1cb33e7f76f76a21069a0d10d4668aefa6', 'serbia-election-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'serbia|vu.i.'), ('kalshi:KXBULGARIAPRES-26NOV15-IYOT', 'bulgaria-election-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'bulgaria|yotova'), ('kalshi:KXFLPROPERTYTAX-26NOV03', 'florida-property-tax-amendment', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'florida amendment 3|florida.*property tax'), ('kalshi:KXCBDECISIONEU-26OCT29-H25', 'ecb-october2026-decision', 'monetary-policy', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'european central bank|ecb'), ('polymarket:0x6be3d6364e9a88a17f1fd993629de7a1a7f37ee23a9b15bf9af66834497bec0e', 'us-nuclear-test-2026', 'security', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'u.s.*test.*nuclear|us.*test.*nuclear'), ('manifold:p5usQPdOgZ', 'german-state-elections-2026', 'politics', 'Require platform final settlement plus matching official outcome; announcement/call time may precede certification. Shared national and regional factors require cluster review.', 'saxony|berlin state|mecklenburg')]

def main():
 OUT.mkdir(exist_ok=True)
 inventory=[json.loads(s) for s in (DATA/'event_inventory.jsonl').read_text().splitlines()]
 partitions=json.loads((DATA/'v2/partition_manifest.json').read_text())
 reserve={r['event_key']:r for r in partitions['reserve']}
 old={r['event_key'] for r in partitions['current_cohort']}
 records=json.loads((DATA/'original_rounds.json').read_text())
 ids={i if ':' in i else 'metaculus:'+i for i,*_ in SPECS}
 def load(r):
  url=f"https://raw.githubusercontent.com/forecastingresearch/forecastbench-datasets/{r['commit_sha']}/datasets/question_sets/{r['round']}-llm.json"
  obj,meta=fetch(url)
  cutoff=(dt.date.fromisoformat(r['round'])+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00'
  if dt.datetime.fromisoformat(r['commit_timestamp'].replace('Z','+00:00'))>=dt.datetime.fromisoformat(cutoff):raise ValueError('Late original commit')
  fields=['source','id','question','background','market_info_resolution_criteria','market_info_open_datetime','market_info_close_datetime','url','freeze_datetime','freeze_datetime_value','freeze_datetime_value_explanation']
  qs=[{k:q.get(k) for k in fields} for q in obj['questions'] if q['source']+':'+str(q['id']) in ids]
  return {'round':r['round'],'information_cutoff_utc':cutoff,'commit_sha':r['commit_sha'],'commit_timestamp':r['commit_timestamp'],'provenance':meta,'questions':qs}
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:rounds=list(pool.map(load,records))
 (OUT/'pinned_rounds.json').write_text(json.dumps(rounds,indent=2)+'\n')
 candidates=[]
 for id,family,topic,caution,pattern in SPECS:
  key=id if ':' in id else 'metaculus:'+id
  assert key not in old
  snapshots=[{'round':r['round'],'information_cutoff_utc':r['information_cutoff_utc'],'commit_sha':r['commit_sha'],'question':q} for r in rounds for q in r['questions'] if q['source']+':'+str(q['id'])==key]
  if not snapshots:continue
  snapshots.sort(key=lambda x:x['round']);first=snapshots[0];q=first['question']
  # Extract rule-linked evidence leads; not admitted historical source packets.
  urls=sorted(set(re.findall(r'https?://[^\s\)\]<>"\\]+',q.get('background') or '')))
  related=[r['event_key'] for r in inventory if re.search(pattern,r['question'],re.I)]
  parts=sorted({reserve[k]['partition'] for k in related if k in reserve})
  c=None
  try:c=float(q['freeze_datetime_value'])
  except (TypeError,ValueError):pass
  if c is not None and not 0<=c<=1:c=None
  close=q.get('market_info_close_datetime');lead=None
  if close:
   try:lead=(dt.datetime.fromisoformat(close.replace('Z','+00:00'))-dt.datetime.fromisoformat(first['information_cutoff_utc'])).total_seconds()/86400
   except ValueError:pass
  candidates.append({'event_key':key,'platform':q['source'],'question':q['question'],'url':q['url'],'proposed_family':family,'topic':topic,'preserved_reserve_partition':reserve[key]['partition'],'related_inventory_event_keys':related,'related_reserve_partitions':parts,'cross_partition_family_review_required':len(parts)>1,'independence_status':'Distinct proposed target family; not statistically certified independent. Shared regional, macro and institutional factors remain.','snapshot_count':len(snapshots),'first_information_cutoff_utc':first['information_cutoff_utc'],'last_available_round':snapshots[-1]['round'],'pinned_question_commit':first['commit_sha'],'rules':q['market_info_resolution_criteria'],'background':q['background'],'dated_crowd_proxy':{'probability':c,'observed_at':q.get('freeze_datetime'),'explanation':q.get('freeze_datetime_value_explanation'),'expert_consensus':None,'human_only_participation_verified':False},'market_close_datetime_NOT_event_deadline':close,'days_to_market_close_NOT_resolution':lead,'short_market_close_lead_flag':lead is not None and lead<14,'target_review_note':caution,'question_linked_source_leads':urls,'evidence_status':'Pinned question and dated market proxy only. External archives and analyst rationales not yet admitted.','outcome_adjudication_status':'pending; outcomes not read by this script','generation_allowed':False,'training_ready':False,'evaluation_ready':False,'remaining_gates':['Review related-event family membership and resolve cross-partition conflicts before assignment.','Verify exact resolution rules and earliest decisive public signal.','Retrieve and review archived facts plus independent analyst commentary before each cutoff.','Check dated consensus provenance and age.','Keep outcome adjudication separate from forecasting inputs.']})
 (OUT/'independent_event_candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in candidates))
 import collections
 report={'candidate_events':len(candidates),'proposed_distinct_families':len({r['proposed_family'] for r in candidates}),'platforms':dict(collections.Counter(r['platform'] for r in candidates)),'topics':dict(collections.Counter(r['topic'] for r in candidates)),'preserved_partition_counts':dict(collections.Counter(r['preserved_reserve_partition'] for r in candidates)),'cross_partition_family_review_flags':sum(r['cross_partition_family_review_required'] for r in candidates),'short_market_close_lead_flags':sum(r['short_market_close_lead_flag'] for r in candidates),'pinned_rounds':len(rounds),'archived_external_sources_admitted':0,'outcome_labels_read':False,'generation_allowed':0,'training_ready':0,'evaluation_ready':0,'selection_basis':'Manual topic-diversity and source-feasibility shortlist from existing resolved inventory; no outcome values used. Resolved-inventory selection is retrospective and not a prospective sample.'}
 (OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
