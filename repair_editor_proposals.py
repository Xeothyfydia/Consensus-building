"""Source-only repairs, preserving every original proposal and all model roles.
The reference anchor is kept separate from the independent initial estimate.
No outcome labels, scores, or timing-audit evidence are loaded by this module.
"""
import collections
import json
import os
from pathlib import Path
import socket
from generate_revision_episodes import ROOT,V2,LocalTeacher,digest,write

def main():
    os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
    def blocked(*a,**kw):raise RuntimeError('Network disabled during inference')
    socket.create_connection=blocked;socket.socket.connect=blocked
    manifest=json.loads((V2/'latest_editor_run.json').read_text());original_folder=ROOT/manifest['run_directory'];body=(original_folder/'episodes.jsonl').read_text();originals=[json.loads(s) for s in body.splitlines()]
    review=json.loads((V2/'source_fidelity_feedback.json').read_text());version=digest({'originals':originals,'review':review,'protocol':'scope-gated-source-repair-v2-immutable-code','engine_code_sha256':__import__('hashlib').sha256((ROOT/'generate_revision_episodes.py').read_bytes()).hexdigest(),'wrapper_code_sha256':__import__('hashlib').sha256(Path(__file__).read_bytes()).hexdigest()})[:16];folder=V2/'reviewed_runs'/version;folder.mkdir(parents=True,exist_ok=True)
    teacher=LocalTeacher(V2/'editor_model_manifest.json');results=[]
    for old in originals:
        feedback=review['feedback'].get(old['event_key']);result=dict(old);result['original_editor_proposal']=old['post_consensus_revision'];result['source_only_review_basis']=review['review_scope']
        if feedback:
            call=json.loads((ROOT/old['post_consensus_revision']['call_file']).read_text());payload=json.loads(json.dumps(call['request']['payload']))
            payload.pop('initial_ai_probability',None)
            # Preserve complete source records in the packet, but don't expose
            # a known-unverified-scope number as an exact-target expert forecast.
            for view in payload.get('analyst_arguments',[]):
                if view.get('reported_probability') is not None and view.get('exact_event_match_verified') is False:
                    view['view']='A numerical forecast exists, but exact target matching is unverified. No numerical expert probability is admitted here; use only its supplied qualitative reasons.'
                    view.pop('reported_probability',None);view.pop('reported_event',None)
            payload.update(source_fidelity_feedback=feedback,previous_model_proposal=old['post_consensus_revision']['output'],reference='Any change is measured from C only. The independent initial estimate is retained by the host for diagnostics and search triggering, not supplied in this repair call.',instruction='Repair the cited factual and attribution issues. Do not invent dates or treat missing information as evidence of absence. Hold C unless additional material evidence justifies a change. Explain the direction relative to C in at most 45 words. Cite the actual supporting source. Give probability, reason, evidence_ids, decision.')
            ids={s['source_id'] for s in payload['facts']}|{s['source_id'] for s in payload.get('analyst_arguments',[])}
            revised=teacher.call(folder/old['episode_id'].replace(':','-').replace('@','-'),'source-repair',payload,ids,old['human_consensus']['crowd_proxy']['probability'])
            result['post_consensus_revision']=revised;result['source_fidelity_repair_requested']=True;result['status']='complete_semantic_review_pending' if revised['status']=='format_valid_semantic_review_pending' else 'source_repair_rejected'
        else:result['source_fidelity_repair_requested']=False
        result['source_fidelity_review']='pending_final_review';result['training_ready']=False;results.append(result)
        (folder/'episodes.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in results));print(old['event_key'],result['status'],result['post_consensus_revision'].get('output'),flush=True)
    complete=[r for r in results if r['status']=='complete_semantic_review_pending'];out={**manifest,'run_directory':str(folder.relative_to(ROOT)),'original_editor_run_directory':manifest['run_directory'],'complete_paired_episodes':len(complete),'decisions':dict(collections.Counter(r['post_consensus_revision']['output']['decision'] for r in complete)),'source_repair_cases':len(review['feedback']),'repair_scope':'Source fidelity and alignment to C only; no labels or diagnostic scores were loaded.','initial_numeric_estimate_hidden_from_repair_editor':True,'structured_unverified_scope_probability_fields_removed':True,'unverified_scope_expert_probabilities_fully_withheld_from_repair_editor':False,'previous_proposals_may_repeat_unverified_numbers':True,'all_original_proposals_preserved':True,'outcome_labels_read':False,'training_ready':0}
    write(folder/'manifest.json',out);write(V2/'latest_reviewed_run.json',out)
if __name__=='__main__':main()
