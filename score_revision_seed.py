"""Post-generation diagnostics only. Never imported by any model generator.
This uses provider outcomes that still await full target/label adjudication.
"""
import collections
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
V2=ROOT/'training_data/v2'
def main():
    reviewed='--reviewed' in sys.argv
    manifest=json.loads((V2/('latest_reviewed_run.json' if reviewed else 'latest_editor_run.json')).read_text());folder=ROOT/manifest['run_directory'];path=folder/'episodes.jsonl';body=path.read_bytes();frozen_hash=hashlib.sha256(body).hexdigest()
    episodes=[json.loads(s) for s in body.decode().splitlines()];labels={r['event_key']:r for r in map(json.loads,(ROOT/'training_data/outcome_labels_DO_NOT_PROMPT.jsonl').read_text().splitlines())};scores=[]
    for r in episodes:
        if r['status']!='complete_semantic_review_pending':continue
        y=labels[r['event_key']]['resolved_to'];estimates={'initial_ai':r['initial_estimate']['output']['probability'],'dated_crowd_proxy':r['human_consensus']['crowd_proxy']['probability'],'naive_blend':r['naive_blend_probability'],'revised_ai':r['post_consensus_revision']['output']['probability']}
        scores.append({'episode_id':r['episode_id'],'event_key':r['event_key'],'event_family':r['event_family'],'partition':r['partition'],'provider_outcome':y,'probabilities':estimates,'brier':{k:(p-y)**2 for k,p in estimates.items()}})
    means={k:sum(r['brier'][k] for r in scores)/len(scores) for k in scores[0]['brier']} if scores else {}
    by_family=collections.defaultdict(list)
    for r in scores:by_family[r['event_family']].append(r)
    family_means={k:sum(sum(r['brier'][k] for r in group)/len(group) for group in by_family.values())/len(by_family) for k in means}
    report={'scope':'Descriptive diagnostics on a source-selected train/development seed, not an untouched test.','outcomes_are_unadjudicated_provider_labels':True,'episodes':len(scores),'families':len(by_family),'predictions_frozen_sha256':frozen_hash,'run_directory':manifest['run_directory'],'event_mean_brier':means,'family_balanced_mean_brier':family_means,'hypothesis_validated':False,'uncertainty_claim':'Too few selected families and pending label/timing/fidelity checks for a general accuracy claim.','rows':scores}
    assert hashlib.sha256(path.read_bytes()).hexdigest()==frozen_hash
    (V2/('reviewed_seed_diagnostic_scores.json' if reviewed else 'seed_diagnostic_scores.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
