import os
import json,run,tempfile
from pathlib import Path
r=run.prepare()
assert run.digest(r)=='0cee6bbf6b5d01e1d0f06ab6f3a0264b2d8618321fcd87e02de084cfaed063cb'
assert run.sha(run.paths['old']/'adapter_model.safetensors')==run.weights['old']
manifest=json.load(open(os.getenv('E17_ARCHIVE','/tmp/hfinal/e17')+'/manifest.json'))
for a in run.weights:
 assert manifest['adapters'][a]['adapter_model.safetensors']==run.weights[a]
 assert manifest['adapters'][a]['adapter_config.json'] in Path('run.py').read_text()
 assert run.weights[a] in (Path('share.sh') if a=='fresh' else Path('run.py')).read_text()
pred={}
for a,(m,_) in run.arms.items():
 ans=json.load(open(os.getenv('E17_ARCHIVE','/tmp/hfinal/e17')+'/'+m+'.json'))
 run.verify(r,ans)
 pred[a]={x['id']:x for x in ans}
s=run.score(r,pred,json.loads(Path('outcomes.json').read_text()))
ref=json.load(open(os.getenv('E17_ARCHIVE','/tmp/hfinal/e17')+'/scores.json'))
for grp in ['primary','overlap']:
 for mode in ['family','checkpoint']:
  for a,(m,_) in run.arms.items():
   t=s[grp+'_all'][mode]
   assert abs(t['brier'][a]-ref[grp][mode]['brier'][m+'_R'])<1e-12
   run.np.testing.assert_allclose(t['gain95'][a+'_vs_crowd'],ref[grp][mode]['gain95'][m+'_R_vs_crowd'],atol=1e-12)
   assert t['gain95']['interaction']==[0,0,0]
with tempfile.TemporaryDirectory() as d:
 f=Path(d)/'test.json'
 run.once(f,s)
 run.once(f,s)
 try:run.once(f,{})
 except AssertionError:pass
 else:raise RuntimeError('tamper test failed')
print('CPU checks passed')
run.check_adapters()
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/'manifest.json'
    meta=dict(arms=run.arms,code=run.sha(Path(run.__file__)),prompts=run.digest(r))
    initial=dict(meta,code='e377b372e9ebccb9b300c045423fe70ba8f6297975967e520b2cd74b602c60b5')
    run.once(f,initial)
    block=Path(d)/'A-000.json'
    block.write_text('[]')
    try:run.save_manifest(f,meta)
    except AssertionError:pass
    else:raise RuntimeError('existing forecast ignored')
    block.unlink()
    run.save_manifest(f,meta)
    assert json.loads((Path(d)/'manifest-before-fix.json').read_text())==initial
    run.save_manifest(f,meta)
    try:run.save_manifest(f,dict(meta,prompts='different'))
    except AssertionError:pass
    else:raise RuntimeError('changed manifest accepted')
    f.unlink()
    run.save_manifest(f,meta)
print('Manifest write, migration, resume and mismatch checks passed')
