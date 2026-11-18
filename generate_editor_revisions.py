"""Stronger, independently pinned offline editor for second-stage training targets.
Initial forecasts are baseline inputs, not gold training targets for the first model.
"""
import collections
import hashlib
import json
import os
from pathlib import Path
import socket
from generate_revision_episodes import ROOT,V2,LocalTeacher,digest,source_fact,retrieve,write
INSTRUCTION='C is the dated crowd/market probability, not your estimate or a verified expert average. Keep C unless a cited fact justifies a small adjustment. Expert arguments deserve more weight than unverified commentary, but qualitative claims are not numerical odds. For hold, say why evidence does not justify moving C. Do not infer future impossibility from missing information. An old report is not a verified current status. Explain briefly and cite facts. Never claim evidence was overlooked by all humans.'
def main():
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    def blocked(*a,**kw):raise RuntimeError('Network disabled during inference')
    socket.create_connection=blocked;socket.socket.connect=blocked
    initial_manifest=json.loads((V2/'latest_revision_run.json').read_text());initial_folder=ROOT/initial_manifest['run_directory']
    initial_records={r['episode_id']:r for r in map(json.loads,(initial_folder/'episodes.jsonl').read_text().splitlines())}
    packets=[json.loads(s) for s in (V2/'revision_episode_packets.jsonl').read_text().splitlines()]
    editor_manifest=json.loads((V2/'editor_model_manifest.json').read_text())
    version=digest({'packets':packets,'initial_run':initial_manifest['run_directory'],'editor_identity':editor_manifest['model_identity_sha256'],'instruction':INSTRUCTION,'decoder':'bounded-grid-v2'})[:16]
    folder=V2/'editor_runs'/version;folder.mkdir(parents=True,exist_ok=True);teacher=LocalTeacher(V2/'editor_model_manifest.json');results=[]
    for e in packets:
        original=initial_records[e['episode_id']];initial=original.get('initial_estimate')
        if not initial or initial.get('status')!='format_valid_semantic_review_pending':continue
        initial_sources=e['factual_sources'][:2];p0=initial['output']['probability'];trace,additional=retrieve(e,initial_sources,p0);facts=initial_sources+additional;c=e['consensus']['crowd_proxy']
        analysts=[{k:s.get(k) for k in ['source_id','author','summary','published_reasons','commentator_tier','independence_group','reported_probability','reported_event','exact_event_match_verified','limitations']} for s in e['analyst_sources']]
        payload={'as_of':e['information_cutoff_utc'],'question':e['question'],'resolution_criteria':e['resolution_criteria'],'initial_ai_probability':p0,'C_crowd_proxy':c,'verified_expert_consensus_probability':None,'published_analyst_arguments':analysts,'public_commentary':e['consensus'].get('public_commentary_by_source',[]),'facts':[source_fact(s) for s in facts],'research_trace':trace,'instruction':INSTRUCTION,'priority':'Documented relevant experts 3, institutional specialist 2, unverified commentary 1. Group repeated reports; do not infer numbers from qualitative views.'}
        answer=teacher.call(folder/e['episode_id'].replace(':','-').replace('@','-'),'editor-revision',payload,{s['source_id'] for s in facts},c['probability'])
        result={'episode_id':e['episode_id'],'event_key':e['event_key'],'event_family':e['event_family'],'partition':e['partition'],'information_cutoff_utc':e['information_cutoff_utc'],'packet_sha256':e['packet_sha256'],'initial_estimate':initial,'initial_model_revision':initial_manifest['model']['revision'],'human_consensus':e['consensus'],'research_trace':trace,'post_consensus_revision':answer,'naive_blend_probability':(p0+c['probability'])/2,'editor_model_revision':editor_manifest['revision'],'editor_model_identity_sha256':editor_manifest['model_identity_sha256'],'status':'complete_semantic_review_pending' if answer['status']=='format_valid_semantic_review_pending' else 'revision_rejected','training_scope':'Second-stage revision only. Initial estimate is an observed baseline input, not a gold probability target.','novel_to_real_human_consensus_verified':False,'source_fidelity_review':'pending','training_ready':False,'remaining_gates':e['remaining_gates']}
        results.append(result);(folder/'episodes.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in results));print(e['event_key'],result['status'],p0,c['probability'],answer.get('output',{}).get('probability'),flush=True)
    complete=[r for r in results if r['status']=='complete_semantic_review_pending'];calls=[json.loads(f.read_text()) for f in folder.glob('*/*.json')]
    manifest={'run_directory':str(folder.relative_to(ROOT)),'initial_run_directory':initial_manifest['run_directory'],'model':editor_manifest,'initial_model':initial_manifest['model'],'episodes_attempted':len(results),'complete_paired_episodes':len(complete),'distinct_events':len({r['event_key'] for r in complete}),'distinct_event_families':len({r['event_family'] for r in complete}),'decisions':dict(collections.Counter(r['post_consensus_revision']['output']['decision'] for r in complete)),'source_fidelity_review':'pending','inference_response_records':len(calls),'network_tools_provided':False,'python_socket_connections_blocked':True,'outcome_labels_read':False,'inference_api_cost_usd':0.0,'training_ready':0,'decoder':'Hold probability fixed to C; adjust chooses C +/- 0.025 or 0.05, clamped to [0,1]. Grammar does not validate factual faithfulness or prove understanding.'}
    write(folder/'manifest.json',manifest);write(V2/'latest_editor_run.json',manifest);print(json.dumps({k:v for k,v in manifest.items() if k not in ['model','initial_model']},indent=2))
if __name__=='__main__':main()
