"""Extract reviewed training labels only, from pinned expanded dataset."""
import json,sys,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'e19b'))
from dataset import cohort
def extract(repo):
    rev='c71f2357ad7a64c907a6acd42aecec8f83bb66ed'
    def read(path):
        return json.loads(subprocess.check_output(['git','-C',repo,'show',rev+':training_data/'+path]))
    keep={r['event_key'] for r in cohort()[0]}
    labels={}
    def add(key,value):
        assert value in (0,1) and labels.get(key,value)==value
        labels[key]=int(value)
    for row in read('simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json'):
        if row['event_key'] in keep:add(row['event_key'],row['label'])
    for src in ['expansion','validation_extension']:
        for k,v in read('multi_checkpoint_v1/'+src+'_labels_DO_NOT_PROMPT.json').items():
            if k in keep:add(k,float(v['outcome_prices'][v['outcomes'].index('Yes')]))
    assert set(labels)==keep and len(labels)==426
    (D/'train_labels_DO_NOT_PROMPT.json').write_text(json.dumps(labels,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':extract(sys.argv[1])
