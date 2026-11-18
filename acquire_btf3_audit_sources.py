"""Acquire new dated leads; live search discoveries never become packet evidence."""
import concurrent.futures,json,re
from pathlib import Path
import reconstruct_history as h
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
# Search discoveries are leads only. No snippets or inferred human odds are imported.
TARGETS={
 'b8f73554':['https://app.primature.gov.mg/article/nomination-du-premier-ministre-15-mars-2026-2','https://samifin.gov.mg/appointment-mamitiana-rajaonarison-prime-minister-head-government-madagascar','https://apanews.net/madagascar-appoints-new-prime-minister/'],
 'c8fd01f6':['https://www.bverwg.de/290426B9VR10.26.0','https://www.bverwg.de/pm/2025/84'],
 'e7e32104':['https://apnews.com/article/d5183cbb646230f9d23908c9a897be3e','https://www.wusf.org/politics-issues/2026-05-01/florida-redistricting-how-new-congressional-map-could-cost-democrats-seats','https://www.arnoldporter.com/-/media/files/perspectives/publications/2026/05/may-2026-capital-snapshotfull-deckfinalv22565922841.pdf'],
 'eebf64ff':['https://www.bundesregierung.de/breg-de/aktuelles/infrastruktur-zukunftsgesetz-2399998','https://dserver.bundestag.de/btd/21/033/2103373.pdf'],
 'ff400f56':['https://tribune.com.pk/story/2605905/k-p-delays-decision-on-local-polls','https://english.capitalnewspoint.com/2026/03/12/petition-filed-in-peshawar-high-court-for-timely-local-body-elections-in-khyber-pakhtunkhwa/'],
 'f7aa0547':['https://www.tcunion.org/wp-content/uploads/2026/05/M-E-D-I-A-002.pdf','https://www.reuters.com/business/world-at-work/workers-new-york-commuter-rail-end-their-strike-after-wage-deal-2026-05-19/','https://www.amny.com/news/lirr-strike-fallout-mta-defends-deal-service-resumes/'],
 '188b4bac':['https://www.bankhapoalim.com/sites/bnhpcom/files/media/com/FinancialReviews/Israel_Weekly_Review_may_03_2026.pdf','https://www.reuters.com/world/middle-east/israel-inflation-rate-holds-19-april-iran-war-boosts-cpi-mm-2026-05-15/','https://www.boi.org.il/media/nm1mrdml/report-on-the-bank-of-israel-s-discussions-prior-to-deciding-on-the-interest-rate-300326.pdf'],
 'cbbae3fd':['https://www.theblock.co/news/regulation/2026-05-15-crypto-market-structure-bill-significant-hurdles-despite-senate-committee-win-analysts-401528','https://www.stifel.com/Newsletters/AdGraphics/InSight/Potomac-Perspectives/2026/PP_051526_2.pdf'],
 'c7840c6b':['https://www.senat.fr/salle-de-presse/communiques-de-presse/presse/31-03-2026/le-senat-adopte-la-liste-noire-des-reseaux-sociaux-interdits-aux-enfants-de-moins-de-15-ans.html','https://www.assemblee-nationale.fr/dyn/opendata/PIONANR5L17B2610.html'],
 '9c26eca9':['https://www.rmt.org.uk/news/rmt-launches-tube-strike-action-over-imposed-four-day/','https://www.rmt.org.uk/news/rmt-accuse-tfl-of-u-turn-in-negotiations-ahead-of-tube-strike/','https://www.rmt.org.uk/news/rmt-suspends-strikes-this-month-in-fake-four-day-week-dispute/','https://www.itv.com/news/london/2026-03-10/london-underground-strikes-tube-drivers-to-walk-out-in-dispute-over-hours'],
 '9ac8aeff':['https://www.lse.co.uk/news/britains-ofwat-planning-to-waive-thames-water-fines-to-2030-ft-says-gf6mquqocstux34.html','https://www.cityam.com/thames-water-could-dodge-fines-under-controversial-new-ofwat-deal/','https://news.bloomberglaw.com/business-and-practice/thames-rescue-deal-stumbles-with-ofwat-board-split-over-approval']}

def main():
 events=list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()));prior=[]
 for path in (ROOT/'training_data').rglob('*acquisition.json'):
  try:
   rows=json.loads(path.read_text())
   if isinstance(rows,list):prior.extend(r for r in rows if isinstance(r,dict) and r.get('original_url'))
  except (ValueError,OSError):pass
 attempted={h.canonical(r['original_url']) for r in prior};plan=[]
 def add(e,u,origin):
  url=h.canonical(u)
  if url in attempted:return
  # Known URL calendar dates are a conservative filter, not proof of publication.
  m=re.search(r'/(20\d\d)[/-](\d{2})[/-](\d{2})',url)
  if m and '-'.join(m.groups())>=e['information_cutoff_utc'][:10]:return
  attempted.add(url);plan.append(dict(event_id=e['event_key'],original_url=url,forecast_cutoff_utc=e['information_cutoff_utc'],discovery_origin=origin,role_hint='new_lead_unverified'))
 for prefix,urls in TARGETS.items():
  e=next(e for e in events if e['question_id'].startswith(prefix))
  for u in urls:add(e,u,'targeted_web_search_gap_audit_2026-11-18')
 for e in events:
  count=0
  for u in dict.fromkeys(re.findall(r'https?://[^\s\)\]<>"\\]+',e['dataset_overview'])):
   if any(s in u for s in ['wikipedia.org','wsj.com','ft.com']):continue
   before=len(plan);add(e,u,'additional_provider_citation_not_previously_requested');count+=len(plan)-before
   if count>=2:break
 # Additional specialist leads must match a question keyword; domain alone is insufficient.
 for r in map(json.loads,(OUT/'source_leads_REVIEW_QUEUE.jsonl').read_text().splitlines()):
  if len(plan)>=170:break
  if r['role_hint']=='expert_lead_unverified' and r['topic_url_score']>=10:
   e=next(e for e in events if e['event_key']==r['event_key']);add(e,r['url'],'topic_matched_specialist_lead_unverified')
 planpath=OUT/'audit_source_plan.json';oldplan=json.loads(planpath.read_text()) if planpath.exists() else [];merged={(r['event_id'],r['original_url']):r for r in oldplan+plan};h.write(planpath,list(merged.values()));path=OUT/'audit_source_acquisition.json';records=json.loads(path.read_text()) if path.exists() else [];done={(r['event_id'],r['original_url']) for r in records};todo=[r for r in plan if (r['event_id'],r['original_url']) not in done]
 print('new audit requests',len(todo),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for r in pool.map(h.lookup,todo):records.append(r);h.write(path,records);print(r['event_id'],r['status'],flush=True)
if __name__=='__main__':main()
