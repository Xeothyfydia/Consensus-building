"""Generate source-cited pilot targets with a durable $5 maximum; no outcome inputs."""
import argparse,datetime as dt,fcntl,json,math,os,re,time,urllib.error,urllib.request
from pathlib import Path
from audit_lifecycle_release import digest,frozen_input,initial_input,consensus_agent_input,probability

ROOT=Path(__file__).resolve().parent;DATA=ROOT/'training_data/lifecycle_v3'
RUN=ROOT/'runs/focused-qwen-2026-11-20';CAP_USD=5.0;MAX_TOKENS=1400;MAX_ATTEMPTS=2
TRACE_RECORDS={}
SYSTEM='Forecast only from the dated evidence provided. No browsing or outside outcome knowledge. Return JSON and brief cited evidence summaries, not hidden reasoning. Distinguish your probability from any source opinion. Earlier statements may concern superseded proposals.'
PROMPTS={
 'initial':'Estimate the event probability independently, using only these facts. Return probability and 1–3 reasons; each reason has source_id, evidence (short paraphrase), and effect (why it matters).',
 'baseline':'Synthesize your own probability from the published views and facts. Respect dates, expertise and shared-source weights. Policy preferences are not outcome forecasts. Never invent analyst odds or call this measured human consensus. Return probability, is_observed_human_probability:false, limitations (missing views/odds), and 2–3 reasons from distinct source IDs, including published commentary. Each reason has source_id, evidence, effect.',
 'corrected':'Start from source_based_baseline.probability. Compare the independent estimate and published views; look for logical gaps or unproved assumptions only when supplied evidence supports them. Keep the baseline if no supported gap exists; otherwise make a small evidence-backed adjustment. Return probability, consensus_probability_used (copy the baseline), and 1–3 reasons with source_id, evidence, effect. Do not attribute your independent estimate to analysts.'}

def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(path,default):return json.loads(path.read_text()) if path.exists() else default
def write(path,value):
 path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_suffix('.tmp');temp.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n');temp.replace(path)
def reservation(messages,config):
 byte_bound=sum(len(m['content'].encode('utf-8')) for m in messages)+512
 return (byte_bound*config['input_price_ceiling_per_million']+MAX_TOKENS*config['output_price_ceiling_per_million'])/1e6
def reserve(ledger,amount):
 total=sum(r['charged_or_reserved_usd'] for r in ledger)
 if not math.isfinite(amount) or amount<0 or total+amount>CAP_USD+1e-12:raise RuntimeError('Five-dollar cap would be exceeded')
 row=dict(kind='model_attempt',started_at=now(),reserved_usd=amount,charged_or_reserved_usd=amount,settled=False);ledger.append(row);return row
def validate_output(stage,out,packet,baseline=None):
 if not isinstance(out,dict):return ['JSON object required']
 errors=[]
 if not probability(out.get('probability')):errors.append('finite probability in [0,1] required')
 facts={s['source_id'] for s in packet['reviewed_factual_notes']};opinions={s['source_id'] for s in packet['expert_opinions']+packet['public_or_stakeholder_opinions']};allowed=facts if stage=='initial' else facts|opinions
 reasons=out.get('reasons',[])
 if not isinstance(reasons,list):return errors+['reasons array required']
 if not reasons:errors.append('cited reasons required')
 for r in reasons:
  if not isinstance(r,dict) or r.get('source_id') not in allowed or not r.get('evidence') or not r.get('effect'):errors.append('each reason needs an allowed source_id, evidence and effect')
 if stage=='baseline':
  cited={r.get('source_id') for r in reasons if isinstance(r,dict)}
  if len(cited)<2 or not cited&opinions:errors.append('cite two distinct sources including published commentary')
  if out.get('is_observed_human_probability') is not False or not out.get('limitations'):errors.append('identify AI synthesis, not measured human probability; state limitations')
 if stage=='corrected' and out.get('consensus_probability_used')!=baseline['probability']:errors.append('copy the exact baseline probability into consensus_probability_used')
 return sorted(set(errors))
def credential():
 value=os.environ.get('OPENROUTER_API_KEY')
 if value:return value
 path=ROOT/'work/lifecycle_v3/credentials/openrouter.key'
 if path.exists():return path.read_text().strip()
 raise RuntimeError('OpenRouter credential is unavailable')
def retain_review(record,old,fields):
 if old.get('semantic_review') and all(old.get(k)==record.get(k) for k in fields):
  record['semantic_review']=old['semantic_review'];record['review_status']=old.get('review_status','semantically_reviewed')
 return record
def call(stage,packet,payload,config,baseline=None):
 folder=RUN/'records-v2-blinded'/digest(packet['checkpoint_id'])[:16]
 messages=[dict(role='system',content=SYSTEM),dict(role='user',content=PROMPTS[stage]+'\n'+json.dumps(payload,ensure_ascii=False))]
 repairs=read(DATA/'semantic_repair_requests_DO_NOT_PROMPT.json',[])
 feedback=[r['feedback'] for r in repairs if r['checkpoint_id']==packet['checkpoint_id'] and r['stage']==stage]
 if feedback:messages[1]['content']+='\nSource-review clarification: '+' '.join(feedback)
 body=dict(model=config['model_id'],messages=messages,temperature=0,max_tokens=MAX_TOKENS,response_format=dict(type='json_object'),reasoning=dict(effort='none',exclude=True),provider=dict(only=[config['provider']],allow_fallbacks=False,require_parameters=True,max_price=dict(prompt=config['input_price_ceiling_per_million'],completion=config['output_price_ceiling_per_million'])))
 request_hash=digest(body)
 path=folder/(stage+'.'+request_hash[:12]+'.json')
 TRACE_RECORDS[(packet['checkpoint_id'],stage)]=str(path.relative_to(ROOT))
 for previous in [folder/(stage+'.json'),RUN/'records'/digest(packet['checkpoint_id'])[:16]/(stage+'.json')]:
  if not path.exists() and previous.exists():
   cached=read(previous,{})
   if cached.get('request_sha256')==request_hash and cached.get('status')=='ok':write(path,cached)
 record=read(path,dict(checkpoint_id=packet['checkpoint_id'],stage=stage,request_sha256=request_hash,attempts=[]))
 if record['request_sha256']!=request_hash:raise RuntimeError('Cached request changed; preserve it and use a new versioned run')
 if record.get('status')=='ok':
  if validate_output(stage,record['output'],packet,baseline):raise RuntimeError('Cached output no longer valid')
  return record['output']
 if record.get('terminal_failure'):raise RuntimeError('Previously recorded terminal failure; no silent retry reset')
 repair=[]
 for attempt in range(len(record['attempts']),MAX_ATTEMPTS):
  send=json.loads(json.dumps(body))
  if repair:send['messages'][1]['content']+='\nFix these output errors: '+'; '.join(repair)
  ledger_path=RUN/'spending_ledger.json';ledger=read(ledger_path,[]);entry=reserve(ledger,reservation(send['messages'],config));entry.update(checkpoint_id=packet['checkpoint_id'],stage=stage,attempt=attempt+1)
  write(ledger_path,ledger);write(path,record)
  trace=dict(at=now(),request_sha256=digest(send),request=send)
  fatal=False
  try:
   req=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=json.dumps(send).encode(),headers={'Authorization':'Bearer '+credential(),'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=55) as response:obj=json.load(response)
   usage=obj.get('usage',{});cost=usage.get('cost')
   if isinstance(cost,(int,float)) and not isinstance(cost,bool) and math.isfinite(cost) and cost>=0:entry.update(reported_cost_usd=cost,charged_or_reserved_usd=cost,settled=True)
   entry.update(response_id=obj.get('id'),actual_model=obj.get('model'),usage=usage)
   if obj.get('model')!=config['model_id']:raise RuntimeError('Unexpected served model')
   if entry['charged_or_reserved_usd']>entry['reserved_usd']+1e-8:raise RuntimeError('Reported charge exceeded conservative reservation')
   content=obj['choices'][0]['message'].get('content') or ''
   trace.update(response_id=obj.get('id'),actual_model=obj.get('model'),content=content,usage=usage)
   out=json.loads(content);repair=validate_output(stage,out,packet,baseline);trace['validation_errors']=repair
   if not repair:record.update(status='ok',output=out)
  except urllib.error.HTTPError as exc:
   try:message=json.loads(exc.read(4000)).get('error',{}).get('message','')
   except (ValueError,TypeError):message=''
   trace.update(http_status=exc.code,error_message=re.sub(r'sk-or-v1-[0-9a-fA-F]+','[REDACTED]',str(message))[:600]);entry['http_status']=exc.code
   fatal=exc.code not in (429,500,502,503,504) or bool(exc.headers.get('Retry-After'))
  except RuntimeError as exc:trace.update(fatal_error=str(exc));fatal=True
  except (ValueError,TypeError,KeyError,IndexError,TimeoutError,urllib.error.URLError) as exc:trace['error_type']=type(exc).__name__
  record['attempts'].append(trace);write(ledger_path,ledger);record['terminal_failure']=fatal;write(path,record)
  if record.get('status')=='ok':
   print(packet['checkpoint_id'],stage,out['probability'],flush=True);return out
  if fatal:raise RuntimeError('Model call stopped; inspect sanitized run record')
  if attempt+1<MAX_ATTEMPTS:time.sleep(2)
 record['terminal_failure']=True;write(path,record);raise RuntimeError('Bounded output repair attempts exhausted')

def run(max_checkpoints=None):
 if (ROOT/'training_data/NUMERIC_BASELINE_POLICY.json').exists():
  raise RuntimeError('Legacy three-stage generator disabled: active policy requires published numerical baselines and correction-only generation.')
 config=read(DATA/'focused_teacher_model_provenance_DO_NOT_PROMPT.json',{})
 if config.get('model_id')!='qwen/qwen3.5-9b':raise RuntimeError('Only the authorized Qwen model is enabled')
 credential();RUN.mkdir(exist_ok=True,parents=True)
 with (RUN/'run.lock').open('w') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  ledger_path=RUN/'spending_ledger.json'
  if not ledger_path.exists():
   previous=read(ROOT/'runs/nrsc-paid-four-models-2026-11-17/spending_ledger.json',[]);prior=sum(x.get('charged_or_reserved_usd',0) for x in previous)
   write(ledger_path,[dict(kind='prior_experiment_conservative_charge',charged_or_reserved_usd=prior,reason='Count earlier tracked paid-model charges/reservations conservatively within the five-dollar ceiling.')])
  packets={p['checkpoint_id']:p for p in [json.loads(s) for s in (DATA/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines()]}
  eligible=read(DATA/'teacher_eligible_checkpoints_DO_NOT_PROMPT.json',[])
  if max_checkpoints is not None:eligible=eligible[:max_checkpoints]
  baseline_path=DATA/'constructed_baseline_reviews_DO_NOT_PROMPT.json';teacher_path=DATA/'lifecycle_teacher_reviews_DO_NOT_PROMPT.json'
  baselines={r['checkpoint_id']:r for r in read(baseline_path,[])};teachers={r['checkpoint_id']:r for r in read(teacher_path,[])}
  for item in eligible:
   p=packets[item['checkpoint_id']]
   if item['input_sha256']!=digest(frozen_input(p)):raise RuntimeError('Evidence packet changed after eligibility audit')
   if dt.datetime.fromisoformat(config['verified_knowledge_no_later_than_utc'])>=dt.datetime.fromisoformat(p['information_cutoff_utc']):raise RuntimeError('Model release bound is after checkpoint')
   initial=call('initial',p,initial_input(p),config)
   baseline=call('baseline',p,consensus_agent_input(p),config)
   corrected=call('corrected',p,dict(evidence=frozen_input(p),independent_ai_estimate=initial,source_based_baseline=baseline),config,baseline)
   b=dict(checkpoint_id=p['checkpoint_id'],input_sha256=digest(consensus_agent_input(p)),baseline_type='ai_synthesized_from_published_analysis',output=baseline,model_provenance=config,generation_record=TRACE_RECORDS[(p['checkpoint_id'],'baseline')],review_status='awaiting_semantic_review')
   t=dict(checkpoint_id=p['checkpoint_id'],input_sha256=digest(frozen_input(p)),initial_input_sha256=digest(initial_input(p)),initial_estimate=initial,corrected_estimate=corrected,consensus_probability=baseline['probability'],baseline_type='ai_synthesized_from_published_analysis',model_provenance=config,generation_records={s:TRACE_RECORDS[(p['checkpoint_id'],s)] for s in ['initial','baseline','corrected']},review_status='awaiting_semantic_review')
   baselines[p['checkpoint_id']]=retain_review(b,baselines.get(p['checkpoint_id'],{}),['input_sha256','output','model_provenance','baseline_type'])
   teachers[p['checkpoint_id']]=retain_review(t,teachers.get(p['checkpoint_id'],{}),['input_sha256','initial_input_sha256','initial_estimate','corrected_estimate','consensus_probability','model_provenance'])
   write(baseline_path,list(baselines.values()));write(teacher_path,list(teachers.values()))
  ledger=read(ledger_path,[]);print('Total charged or reserved USD including earlier tracked experiment:',sum(r['charged_or_reserved_usd'] for r in ledger),flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--max-checkpoints',type=int);args=parser.parse_args();run(args.max_checkpoints)
