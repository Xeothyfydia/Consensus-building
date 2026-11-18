"""Export REVIEW candidates for the second-stage model; never bypass training gates.
The initial model's probability is an input, not a gold supervision target.
"""
import collections
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
V2=ROOT/'training_data/v2'
def main():
    manifest=json.loads((V2/'latest_editor_run.json').read_text());folder=ROOT/manifest['run_directory']
    records=[json.loads(s) for s in (folder/'episodes.jsonl').read_text().splitlines()];out=[];rejected=[]
    for r in records:
        if r['partition']!='train_candidate':rejected.append({'episode_id':r['episode_id'],'reason':'development-exposed partition'});continue
        revision=r['post_consensus_revision']
        if revision['status']!='format_valid_semantic_review_pending':rejected.append({'episode_id':r['episode_id'],'reason':'generation/format rejected'});continue
        call=json.loads((ROOT/revision['call_file']).read_text());request=call['request']
        out.append({'episode_id':r['episode_id'],'event_key':r['event_key'],'event_family':r['event_family'],'partition':r['partition'],'candidate_status':'DO_NOT_TRAIN_REVIEW_PENDING','training_ready':False,'messages':[{'role':'system','content':request['system']},{'role':'user','content':json.dumps(request['payload'],ensure_ascii=False)},{'role':'assistant','content':json.dumps(revision['output'],ensure_ascii=False)}],'source_run':manifest['run_directory'],'target_kind':'Second-stage teacher output, not ground-truth probability or private thought process.','remaining_gates':r['remaining_gates']})
    family_counts=collections.Counter(r['event_family'] for r in out)
    for r in out:r['proposed_family_balancing_weight']=1/family_counts[r['event_family']]
    (V2/'candidate_revision_sft_DO_NOT_TRAIN.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out))
    (V2/'approved_training.jsonl').write_text('')
    report={'candidate_records':len(out),'candidate_events':len({r['event_key'] for r in out}),'candidate_families':len(family_counts),'approved_training_records':0,'excluded':rejected,'generation_is_not_semantic_or_temporal_approval':True,'initial_forecasts_are_inputs_only':True}
    (V2/'export_status.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
