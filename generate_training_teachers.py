"""Generate provisional, source-cited teacher records using zero-price routes only.
No labels are read. Neither citation validation nor fluent explanations establish truth.
"""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import pilot

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'
OUT=DATA/'teacher_calls'
MODEL='nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free'
INITIAL='Estimate P(YES) using only these archived facts and the exact criteria. Return JSON: {"probability":0.5,"reasons":[{"source_id":"S...","evidence":"specific supplied fact","effect":"why it affects the estimate"}],"uncertainties":["..."]}. Give at least two short, source-cited reasons. Do not invent analysts or use later knowledge. Give a brief evidence explanation, not private deliberations.'
HUMAN='Summarize only the published analyst views supplied below. Return JSON: {"reasons":[{"source_id":"S...","evidence":"published view and its stated reason","effect":"relevance and limits for this exact question"}],"limitations":["..."]}. Cite only supplied analyst IDs. Do not assign probabilities, average qualitative views, or claim these views explain a market price. Give at least one source-cited summary.'

def errors(obj,ids,kind):
    issues=[]
    if kind=='initial' and not pilot.valid_probability(obj.get('probability')):issues.append('probability must be a finite fraction between zero and one')
    reasons=obj.get('reasons')
    if not isinstance(reasons,list) or len(reasons)<(2 if kind=='initial' else 1):return issues+['missing sufficient source-cited reasons']
    for r in reasons:
        if not isinstance(r,dict) or r.get('source_id') not in ids:issues.append('unknown or missing source ID');continue
        for key in ['evidence','effect']:
            if not isinstance(r.get(key),str) or len(r[key].strip())<12:issues.append('missing specific '+key)
    if kind=='human' and any(k in obj for k in ['probability','expert_consensus_probability']):issues.append('do not generate consensus probabilities')
    return issues

def generate(packet,kind):
    sources=packet['factual_sources'] if kind=='initial' else packet['analyst_sources']
    ids={s['source_id'] for s in sources}
    evidence=[{k:s[k] for k in ['source_id','summary','published_reasons','limitations']} for s in sources]
    base={'as_of':packet['information_cutoff_utc'],'question':packet['question'],'resolution_criteria':packet['resolution_criteria'],'sources':evidence,'instruction':INITIAL if kind=='initial' else HUMAN}
    name=hashlib.sha256(packet['checkpoint_id'].encode()).hexdigest()[:16]+'-'+kind
    for revision in range(2):
        try:obj=pilot.call(OUT,name+f'-r{revision}',MODEL,base,'teacher',max_tokens=8192)
        except RuntimeError:return {'status':'generation_failed','kind':kind,'call_prefix':name}
        issues=errors(obj,ids,kind)
        if not issues:return {'status':'format_valid_semantic_review_pending','kind':kind,'output':obj,'repair_reprompts':revision,'call_prefix':name}
        base={**base,'previous_answer':obj,'repair_instruction':'Correct these validation issues using only supplied evidence: '+ '; '.join(issues)}
    return {'status':'invalid_after_reprompt','kind':kind,'validation_errors':issues,'call_prefix':name}

def episode(p):
    initial=generate(p,'initial')
    human=generate(p,'human') if p['analyst_sources'] else {'status':'missing_published_analyst_reasons'}
    return {'checkpoint_id':p['checkpoint_id'],'event_key':p['event_key'],'provisional_split':p['provisional_split'],'information_cutoff_utc':p['information_cutoff_utc'],'model':MODEL,'initial_estimate':initial,'human_consensus':p['human_consensus'],'published_analyst_summary':human,'training_ready':False,'blockers':p['coverage']['blockers'],'semantic_review':'pending','rationales':'Brief reported explanations, not private thought processes.'}

def main():
    pilot.MODELS=[MODEL];pilot.check_free();OUT.mkdir(exist_ok=True)
    packets=[json.loads(s) for s in (DATA/'checkpoints.jsonl').read_text().splitlines()]
    # Generate every evidence-eligible checkpoint, not outcome-selected examples.
    selected=[p for p in packets if p['teacher_generation_eligible']]
    records=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for record in pool.map(episode,selected):
            records.append(record)
            (DATA/'provisional_teacher_records.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records))
            print('Recorded',len(records),'of',len(selected),flush=True)
    summary={'records':len(records),'events':len({r['event_key'] for r in records}),'training_ready':0,'free_only':True,'model':MODEL,'initial_statuses':{},'human_statuses':{},'repair_reprompts':sum(r[k].get('repair_reprompts',0) for r in records for k in ['initial_estimate','published_analyst_summary'])}
    for key,outkey in [('initial_estimate','initial_statuses'),('published_analyst_summary','human_statuses')]:
        for r in records:status=r[key]['status'];summary[outkey][status]=summary[outkey].get(status,0)+1
    calls=[json.loads(f.read_text()) for f in OUT.glob('*.json')]
    usages=[a['usage'] for c in calls for a in c.get('attempts',[]) if 'usage' in a]
    summary.update(api_call_records=len(calls),reported_usage_entries=len(usages),usage_entries_with_explicit_cost=sum('cost' in u for u in usages),reported_cost_usd=sum(float(u.get('cost') or 0) for u in usages),usage_entries_missing_cost=sum('cost' not in u for u in usages))
    pilot.write(DATA/'teacher_generation_summary.json',summary);print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
