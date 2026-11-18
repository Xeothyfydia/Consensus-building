"""Free offline consensus critique pilot. No outcomes or prior answers in prompts."""
import datetime as dt
import hashlib
import json
import math
import os
import socket
import time
from pathlib import Path
from generate_revision_episodes import ROOT, V2, SYSTEM, LocalTeacher, digest, write
from export_revision_candidates import canonical_payload

INSTRUCTION = '''C is the dated crowd/market probability, not a verified expert average. Treat it as a strong starting point. Check supplied arguments for logical gaps or unproved assumptions. Do not invent the crowd's reasoning: analyst arguments are not necessarily its reasons. A possible weakness alone is not evidence for a change. Adjust only if cited, cutoff-valid evidence supports the weakness and its direction; evidence here is not proof humans overlooked it. Otherwise hold C. Missing information is not evidence of absence; an old report is not verified current status. Decide hold, increase or decrease. Choose the size yourself, keeping any change small and proportional to evidence. Return probability (0–1), decision, a reason of at most 60 words identifying the supported weakness or why no change is warranted, and evidence_ids. Distinguish your judgment from published forecasts.'''


def schema(ids):
    props = {'probability': {'type': 'number', 'minimum': 0, 'maximum': 1},
             'decision': {'type': 'string', 'enum': ['hold', 'increase', 'decrease']},
             'reason': {'type': 'string'},
             'evidence_ids': {'type': 'array', 'items': {'type': 'string', 'enum': sorted(ids)}, 'maxItems': 3}}
    return {'type': 'object', 'properties': props, 'required': list(props), 'additionalProperties': False}


def validate(out, c, ids):
    errors = []
    p = out.get('probability')
    valid = type(p) in (int, float) and math.isfinite(p) and 0 <= p <= 1
    if not valid: errors.append('probability must be a finite fraction in [0,1]')
    d = out.get('decision')
    if d not in ['hold', 'increase', 'decrease']: errors.append('invalid decision')
    if valid and ((d == 'hold' and abs(p-c) > 1e-9) or (d == 'increase' and p <= c) or (d == 'decrease' and p >= c)):
        errors.append('hold equals C; increase exceeds C; decrease is below C')
    cited = out.get('evidence_ids')
    if not isinstance(cited, list) or any(i not in ids for i in cited): errors.append('use supplied evidence IDs only')
    if d in ['increase', 'decrease'] and not cited: errors.append('a change requires supporting citations')
    if not isinstance(out.get('reason'), str) or len(out['reason'].strip()) < 20: errors.append('provide a brief cited explanation')
    # No numerical adjustment cap: magnitude is genuinely model-selected.
    return errors


def main():
    from llama_cpp import LlamaGrammar
    os.environ.update(HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')
    def blocked(*a, **kw): raise RuntimeError('Inference network disabled')
    socket.create_connection = blocked
    socket.socket.connect = blocked
    prior = json.loads((V2/'latest_editor_run.json').read_text())
    rows = [json.loads(s) for s in (ROOT/prior['run_directory']/'episodes.jsonl').read_text().splitlines()]
    model = json.loads((V2/'editor_model_manifest.json').read_text())
    codehash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    version = digest({'source_run': prior['run_directory'], 'code': codehash, 'model': model['model_identity_sha256'], 'instruction': INSTRUCTION})[:16]
    folder = V2/'critique_runs'/version
    folder.mkdir(parents=True, exist_ok=True)
    teacher = LocalTeacher(V2/'editor_model_manifest.json')
    results = []
    for r in rows:
        oldcall = json.loads((ROOT/r['post_consensus_revision']['call_file']).read_text())
        payload = canonical_payload(oldcall['request']['payload'])
        payload['instruction'] = INSTRUCTION
        ids = {s['source_id'] for s in payload['facts'] + payload.get('analyst_arguments', [])}
        c = payload['C']
        for attempt in range(3):
            request = {'system': SYSTEM, 'payload': payload, 'schema': schema(ids), 'model_identity': model['model_identity_sha256'], 'temperature': 0, 'max_tokens': 300, 'runtime': {'context':2048,'batch':32,'threads':3}}
            callfile = folder/(r['episode_id'].replace(':','-').replace('@','-') + '-' + digest(request)[:16] + '.json')
            if callfile.exists(): record = json.loads(callfile.read_text())
            else:
                started = time.monotonic()
                response = teacher.model.create_chat_completion(messages=[{'role':'system','content':SYSTEM},{'role':'user','content':json.dumps(payload, ensure_ascii=False)}],grammar=LlamaGrammar.from_json_schema(json.dumps(schema(ids)),verbose=False),temperature=0,max_tokens=300)
                text = response['choices'][0]['message']['content']
                record = {'request':request,'request_sha256':digest(request),'response_content':text,'usage':response.get('usage'),'runtime_seconds':time.monotonic()-started,'created_at_utc':dt.datetime.now(dt.timezone.utc).isoformat()}
                try: record['output'] = json.loads(text)
                except (ValueError, TypeError): pass
            errors = validate(record['output'],c,ids) if 'output' in record else ['Return complete JSON']
            record['validation_errors'] = errors
            write(callfile,record)
            if not errors: break
            payload = {**payload,'previous_answer':record.get('output',record['response_content']),'repair':'Correct format/decision errors only: '+'; '.join(errors)}
        results.append({k:r[k] for k in ['episode_id','event_key','event_family','partition','information_cutoff_utc','packet_sha256'] } | {'C':c,'output':record.get('output'),'status':'format_valid_semantic_review_pending' if not errors else 'rejected','call_file':str(callfile.relative_to(ROOT)),'repair_prompts':attempt,'training_ready':False})
        (folder/'episodes.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in results))
        print(r['event_key'],results[-1]['status'],record.get('output'),flush=True)
    manifest = {'run_directory':str(folder.relative_to(ROOT)),'source_run':prior['run_directory'],'model':model,'script_sha256':codehash,'instruction':INSTRUCTION,'events':len(results),'complete':sum(r['status']=='format_valid_semantic_review_pending' for r in results),'outcome_labels_read':False,'prior_model_answers_supplied':False,'initial_numeric_estimate_supplied':False,'hard_adjustment_cap':None,'network_tools_provided':False,'python_socket_connections_blocked':True,'inference_api_cost_usd':0,'training_ready':False,'scope':'Prompt experiment on previously exposed pilot; not held-out evaluation.'}
    write(folder/'manifest.json',manifest)
    write(V2/'latest_critique_run.json',manifest)

if __name__ == '__main__': main()
