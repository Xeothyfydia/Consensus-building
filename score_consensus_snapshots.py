"""Score the completed crowd timeline separately from information snapshots."""
import datetime as dt
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def main():
    data=ROOT/'data/consensus_snapshots'
    timeline=data/'crowd_timeline.json'
    observations=json.loads(timeline.read_text())
    label_file=ROOT/'data/retrospective-candidates/current_events_shortlist.json'
    question=next(r for r in json.loads(label_file.read_text())['questions'] if str(r['question']['id'])=='42088')
    label=question['resolution']
    if label['resolved'] is not True or type(label['resolved_to']) not in (int,float) or label['resolved_to'] not in (0,1):raise ValueError('Resolved binary outcome required')
    rows=[{'observation_at_utc':r['observed_at_utc'],'snapshot_round':r['round'],'probability':round(r['probability'],10),'brier_score':round((r['probability']-label['resolved_to'])**2,10),'naive_blend':None,'naive_blend_reason':'No independent AI forecast exists at this cutoff.'} for r in observations]
    result={'scored_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'event_id':'42088','outcome':label['resolved_to'],'resolution_record':label,'timeline_sha256':hashlib.sha256(timeline.read_bytes()).hexdigest(),'resolution_source_sha256':hashlib.sha256(label_file.read_bytes()).hexdigest(),'scores':rows,'independent_event_count':1,'mean_brier_is_not_independent_event_accuracy':True}
    (data/'descriptive_crowd_scores.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Scored',len(rows),'observations of one event')

if __name__=='__main__':main()
