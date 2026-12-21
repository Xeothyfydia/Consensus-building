"""CPU-only replay. Use real frozen archives, fake GPU loader and pre-filled batches."""
import tempfile,sys
from types import SimpleNamespace
from unittest.mock import patch
import compare as c

def replay():
    groups=c.load(c.OUT/'inputs.json')
    assert c.de.digest(groups)==c.NEW
    with tempfile.TemporaryDirectory() as tmp:
        for a,(mod,*_) in c.ARCH.items():
            for k in range(5):
                name=a+str(k)
                _,p=c.reference(name,False)
                report=c.g.score(groups,{'conservative':p,'neutral':p})
                for r in report.values():
                    for mode in ['family','checkpoint']:
                        for arm in ['full','E09R','full_cap5','E09R_cap5']:
                            assert r[mode]['gain95'][f'neutral_{arm}_vs_conservative_{arm}']==[0,0,0]
                if k:continue
                d=c.Path(tmp)/name
                d.mkdir()
                c.once(d/'manifest.json',dict(replay=True))
                for split,arm,j,batch in c.g.batches(groups):
                    c.once(d/f'{split}-{arm}-{j}.json',[p[split][arm][r['id']] for r in batch])
                fake=SimpleNamespace(to=lambda _:SimpleNamespace(eval=lambda:None),generation_config=SimpleNamespace(eos_token_id=1))
                tok=SimpleNamespace(eos_token_id=1,convert_tokens_to_ids=lambda _:2)
                with patch.dict(sys.modules,torch=SimpleNamespace(),peft=SimpleNamespace()),patch.object(mod,'model',return_value=fake),patch('builtins.print'):
                    mod.predict(tok,groups,d,k)
                assert c.load(d/'predictions.json')==p
    print('Matched null comparisons and checkpoint replay passed')
if __name__=='__main__': replay()
