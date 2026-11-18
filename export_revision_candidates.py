"""Export REVIEW candidates for the second-stage model; never bypass training gates.
The initial model's probability is an input, not a gold supervision target.
"""
import collections
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
V2=ROOT/'training_data/v2'
def canonical_payload(original):
    payload=json.loads(json.dumps(original))
    for key in ['source_fidelity_feedback','previous_model_proposal','reference','initial_ai_probability','source_fidelity_correction']:
        payload.pop(key,None)
    for view in payload.get('analyst_arguments',[]):
        if view.get('reported_probability') is not None and view.get('exact_event_match_verified') is False:
            view['view']='An expert forecast exists but exact target matching is unverified. Its numerical estimate is withheld; only the supplied qualitative reasons are admitted.'
            view.pop('reported_probability',None);view.pop('reported_event',None)
    payload['instruction']='C is the dated crowd/market anchor, not your independent estimate or a verified expert average. Hold unless a cited additional fact warrants a change of at most five percentage points. Explain direction relative to C briefly. Missing information is not evidence of absence. Do not invent dates or current status. Cite each actual supporting source.'
    return payload

def main():
    pointer=V2/'latest_reviewed_run.json' if (V2/'latest_reviewed_run.json').exists() else V2/'latest_editor_run.json'
    manifest=json.loads(pointer.read_text());folder=ROOT/manifest['run_directory']
    records=[json.loads(s) for s in (folder/'episodes.jsonl').read_text().splitlines()];out=[];rejected=[]
    review_path=V2/'final_source_reviews.json'
    review_data=json.loads(review_path.read_text()) if review_path.exists() else {}
    source_reviews={r['episode_id']:r for r in review_data.get('reviews',[])} if review_data.get('source_run_directory')==manifest['run_directory'] else {}
    for r in records:
        if r['partition']!='train_candidate':rejected.append({'episode_id':r['episode_id'],'reason':'development-exposed partition'});continue
        revision=r['post_consensus_revision']
        if revision['status']!='format_valid_semantic_review_pending':rejected.append({'episode_id':r['episode_id'],'reason':'generation/format rejected'});continue
        call=json.loads((ROOT/revision['call_file']).read_text());request=call['request'];student_payload=canonical_payload(request['payload']);target=json.loads(json.dumps(revision['output']));target['evidence_ids']=list(dict.fromkeys(target['evidence_ids']))
        review=source_reviews.get(r['episode_id'],{})
        if review and review.get('reviewed_call_file')!=revision['call_file']:raise RuntimeError('Stale source review')
        if target.get('decision')=='adjust' and review.get('material_novelty_verified') is not True:
            rejected.append({'episode_id':r['episode_id'],'reason':'Material additional-evidence basis for adjustment remains unverified'})
            continue
        for edit in review.get('declared_target_text_edits',[]):
            if edit['old'] not in target['reason']:raise RuntimeError('Stale editorial correction')
            target['reason']=target['reason'].replace(edit['old'],edit['new'])
        out.append({'episode_id':r['episode_id'],'event_key':r['event_key'],'event_family':r['event_family'],'partition':r['partition'],'candidate_status':'DO_NOT_TRAIN_REVIEW_PENDING','training_ready':False,'messages':[{'role':'system','content':request['system']},{'role':'user','content':json.dumps(student_payload,ensure_ascii=False)},{'role':'assistant','content':json.dumps(target,ensure_ascii=False)}],'source_run':manifest['run_directory'],'target_normalization':'Identical citations deduplicated; any declared date/reference copyedits are listed separately. Probabilities unchanged.','declared_target_text_edits':review.get('declared_target_text_edits',[]),'model_reason_verbatim':revision['output']['reason'],'source_review':review.get('review_status','pending'),'reviewer_feedback_not_in_student_input':True,'initial_numeric_estimate_is_host_metadata_only':True,'target_kind':'Second-stage teacher output, not ground-truth probability or private thought process.','remaining_gates':r['remaining_gates']})
    family_counts=collections.Counter(r['event_family'] for r in out)
    for r in out:r['proposed_family_balancing_weight']=1/family_counts[r['event_family']]
    (V2/'candidate_revision_sft_DO_NOT_TRAIN.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out))
    (V2/'approved_training.jsonl').write_text('')
    report={'candidate_records':len(out),'candidate_events':len({r['event_key'] for r in out}),'candidate_families':len(family_counts),'approved_training_records':0,'excluded':rejected,'generation_is_not_semantic_or_temporal_approval':True,'initial_forecasts_are_inputs_only':True}
    (V2/'export_status.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
