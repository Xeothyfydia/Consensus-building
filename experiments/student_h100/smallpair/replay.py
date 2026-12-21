"""Offline CPU test on existing conservative archives, no new forecasts."""
from study_pair import *
import tempfile
from unittest.mock import patch
from types import SimpleNamespace
import study_pair as sp
def test():
    _,packs=inputs()
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for prefix,source in [('S','Q0'),('L','G0')]:
            _,raw=prior.reference(source,False)
            d=root/(prefix+'0')
            d.mkdir()
            for style,group in packs.items():
                for split,arm,j,batch in g.batches(group):
                    once(d/f'{style}-{split}-{arm}-{j}.json',[raw[split][arm][r['id']] for r in batch])
            with patch.dict(sys.modules,torch=SimpleNamespace()),patch('builtins.print'):
                preds=predict(prefix,SimpleNamespace(convert_tokens_to_ids=lambda _:1),
                              SimpleNamespace(generation_config=SimpleNamespace(eos_token_id=[1])),packs,d)
            report=scores(packs['conservative'],preds)
            for split,x in report.items():
                for mode in ['family','checkpoint']:
                    for arm in ['full','E09R','full_cap5','E09R_cap5']:
                        assert x[mode]['gain95'][f'neutral_{arm}_vs_conservative_{arm}']==[0,0,0]
            for k in range(5):
                name=prefix+str(k);p=root/name;p.mkdir(exist_ok=True)
                once(p/'predictions.json',preds);once(p/'manifest.json',{})
                once(p/'freeze.json',{f:sha(p/f) for f in ('predictions.json','manifest.json')})
                once(p/'scores.json',report)
                g.archive(p,['predictions.json','manifest.json','freeze.json','scores.json'],name+'.zip')
        with patch.object(sp,'ROOT',root):combine()
        with zipfile.ZipFile(root/'small-pair.zip') as z:assert z.testzip() is None
    print('Replay, paired comparisons and packaging passed')
if __name__=='__main__':test()
