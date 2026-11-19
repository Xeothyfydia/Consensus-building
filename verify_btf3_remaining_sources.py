"""Acquire label-audit leads for every unadjudicated event, strictly outside prompts.
Retrieval is not adjudication. Missing or challenge pages cannot verify a label.
"""
import concurrent.futures,datetime as dt,hashlib,json,re,subprocess,threading,urllib.error,urllib.parse,urllib.request
from pathlib import Path
from btf3_payloads import decode_payload,readability_issues
from extract_training_review_text import Text
from extract_expansion_main import Main
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3';CACHE=ROOT/'work/btf3/remaining_outcome_sources'
LOCK=threading.Lock();BLOCKED=set();MAX_BYTES=2*1024*1024

def urls(text):
 found=[]
 for u in re.findall(r'https?://[^\s<>"\]]+',text):
  u=u.rstrip('.,;:*')
  while u.endswith(')') and u.count(')')>u.count('('):u=u[:-1]
  if u not in found:found.append(u)
 return found

def score(u):
 p=urllib.parse.urlsplit(u);h=p.hostname or '';v=0
 if any(x in h for x in ['gov','parliament','senat.fr','senado','congreso','un.org','pca-cpa','pcacases','judiciary','rbi.org','boi.org','ccourt','mofa','kantei','europarl']):v+=20
 if any(x in h for x in ['reuters','apnews','scobserver','bbc','france24','aps.sn','agenciabrasil']):v+=8
 if len(p.path.strip('/'))<12:v-=30
 if any(x in h for x in ['wikipedia','namu.wiki','youtube','facebook','twitter','x.com']):v-=40
 if any(x in u for x in ['/search','?s=','/category/','/tag/','/news/press-releases/']) and len(p.path)<35:v-=10
 if any(x in h for x in ['thehindu','haaretz','ft.com','wsj.com','globeandmail']):v-=15
 return v

def get(r):
 url=r['url'];host=urllib.parse.urlsplit(url).hostname;key=hashlib.sha256(url.encode()).hexdigest();path=CACHE/(key+'.bin');txt=CACHE/(key+'.txt');meta=CACHE/(key+'.json')
 if meta.exists():return dict(r,**json.loads(meta.read_text()))
 with LOCK:
  if host in BLOCKED:return dict(r,status='host_blocked_previously_no_retry',forecast_input_forbidden=True)
 record=dict(retrieved_at_utc=dt.datetime.now(dt.timezone.utc).isoformat(),forecast_input_forbidden=True)
 try:
  p=urllib.parse.urlsplit(url)
  if p.scheme not in ['http','https'] or not p.hostname or p.username or p.hostname in ['localhost','127.0.0.1','::1']:raise ValueError('Invalid public URL')
  request_url=urllib.parse.urlunsplit((p.scheme,p.netloc,urllib.parse.quote(p.path,safe='/%:@'),urllib.parse.quote(p.query,safe='=&%/?():,+'),''))
  req=urllib.request.Request(request_url,headers={'User-Agent':'Consensus-building source verification research','Accept-Encoding':'identity'})
  with urllib.request.urlopen(req,timeout=20) as f:
   body=f.read(MAX_BYTES+1);encoding=f.headers.get('Content-Encoding');record.update(http_status=f.status,final_url=f.url,content_encoding=encoding)
  if len(body)>MAX_BYTES:raise ValueError('Source exceeds bounded download limit')
  path.write_bytes(body);record.update(payload_sha256=hashlib.sha256(body).hexdigest(),payload_bytes=len(body),payload_file=str(path.relative_to(ROOT)))
  decoded=decode_payload(body,encoding)
  if decoded.startswith(b'%PDF'):
   pdf=path.with_suffix('.pdf');pdf.write_bytes(decoded);subprocess.run(['pdftotext','-layout',str(pdf),str(txt)],capture_output=True,check=True)
  else:
   html=decoded.decode(errors='replace');p=Text();p.feed(html);m=Main();m.feed(html);a='\n'.join(m.article);b='\n'.join(m.main);s=b if len(b)>len(a) and len(b)>400 else a if len(a)>400 else b if len(b)>400 else '\n'.join(p.parts);txt.write_text(s)
  content=txt.read_text(errors='replace');issues=readability_issues(content)
  if any(x in content[:1500].lower() for x in ['access denied','enable javascript and cookies to continue','just a moment...','pardon our interruption']):issues.append('challenge_or_access_page')
  record.update(reading_file=str(txt.relative_to(ROOT)),reading_characters=len(content),issues=issues,status='retrieved_unreviewed_not_adjudicated' if not issues else 'excluded_unusable_body')
 except urllib.error.HTTPError as exc:
  record.update(status='http_unavailable_not_adjudicated',http_status=exc.code)
  if exc.code in [401,403,429]:
   with LOCK:BLOCKED.add(host)
 except Exception as exc:record.update(status='unavailable_not_adjudicated',error=type(exc).__name__,details=str(exc)[:140])
 meta.write_text(json.dumps(record,indent=2)+'\n');return dict(r,**record)

def main():
 CACHE.mkdir(parents=True,exist_ok=True);events={e['event_key']:e for e in map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines())};done={e['event_key'] for e in json.loads((OUT/'label_adjudication_status.json').read_text())};plan=[];discovery=[]
 for l in map(json.loads,(OUT/'outcomes_DO_NOT_PROMPT.jsonl').read_text().splitlines()):
  if l['event_key'] in done:continue
  es=events[l['event_key']];us=urls(l['resolution_explanation']);discovery.append(dict(event_key=l['event_key'],question=es['question'],leads=len(us),no_labels_in_this_row=True))
  ranked=sorted(enumerate(us),key=lambda x:(-score(x[1]),x[0]));chosen=[];hosts=set()
  for _,url in ranked:
   host=urllib.parse.urlsplit(url).hostname
   if host in hosts:continue
   hosts.add(host);chosen.append(url)
   if len(chosen)==2:break
  for u in chosen:plan.append(dict(event_key=l['event_key'],url=u,discovery_origin='provider_resolution_explanation_lead_NOT_verified',source_priority_score=score(u)))
 (OUT/'remaining_outcome_source_plan_DO_NOT_PROMPT.json').write_text(json.dumps(plan,indent=2)+'\n');(OUT/'remaining_label_review_inventory.json').write_text(json.dumps(discovery,indent=2)+'\n');path=OUT/'remaining_outcome_acquisition_DO_NOT_PROMPT.json';results=[]
 print('Events to check',len(discovery),'source requests',len(plan),flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for r in pool.map(get,plan):
   results.append(r);temp=path.with_suffix('.tmp');temp.write_text(json.dumps(results,indent=2)+'\n');temp.replace(path);print(r['event_key'][5:13],r['status'],flush=True)
if __name__=='__main__':main()
