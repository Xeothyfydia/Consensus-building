"""Post-hoc neutral vs conservative replay. Never train or overwrite weekend files."""
import sys, json, io, zipfile, re, hashlib, os
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'qwen4'))
import four as q
from four import shared as g, de, sha, load, once, v
import e40
if not __debug__: raise RuntimeError("Run without -O")
OUT=g.ROOT/'neutral-four-v1'
ARCH={'G':(g,'gemma-four.zip','5805a720ee70f89f3b1f885f0d8633c41e97180cc749c05c9e4201b460beb6c5'),
      'Q':(q,'qwen-four.zip','cf6d94e6b36fd4aa742424cbd8caeec343fac9a8317722079661aad192f2329e')}
OLD='830e4f5202b362b51dd4108fb8718c15fcf1b24d7fda856387dfbff37ebf6887'
def neutral(msg,c,removed):
    pre,quote,rest=re.split(r'\nAs of \d{4}-\d\d-\d\d, the crowd probability is (\d\.\d+)\.\n',msg[1]['content'])
    packet,again,_=re.split(r'The crowd probability for Yes is (\d\.\d+)\.',rest)
    assert quote==again and float(quote)==c and 'Optional background:\n[None]' in packet
    facts=packet.split('HARD NUMBERS\n')[1].strip().split('\n\n',1)[1].strip()
    assert (facts=='[No data supplied.]')==removed
    body=pre.rstrip()+('' if removed else '\n\nHARD NUMBERS\n'+facts)
    return [dict(role='system',content=e40.SYSTEM),dict(role='user',content=body+'\n\n'+e40.FIELD+quote+'\n\n'+e40.END)]
def prepare():
    _,groups=g.data()
    assert de.digest(groups)==OLD
    standard={r['id']:r['standard'] for r in de.b.prepare()}
    for split,rows in groups.items():
        for r in rows:
            for key in ['full','messages']:
                r[key]=neutral(r[key],r['crowd'],key=='messages' and r['repeat'])
            assert (r['messages']!=r['full'])==r['repeat']
            if split=='test': assert r['messages']==standard[r['id']]
    assert sum(len(b) for *_,b in g.batches(groups))==797
    print('Neutral prompt digest',de.digest(groups))
    OUT.mkdir(exist_ok=True,parents=True)
    once(OUT/'inputs.json',groups)
    return groups

def unpack(z):
    assert z.testzip() is None
    for f,h in json.loads(z.read('freeze.json')).items():
        assert hashlib.sha256(z.read(f)).hexdigest()==h
    return json.loads(z.read('manifest.json')),json.loads(z.read('predictions.json'))

def reference(name,verify=True):
    mod,file,h=ARCH[name[0]]
    path=mod.OUT/file
    assert sha(path)==h,path
    with zipfile.ZipFile(path) as outer:
        with zipfile.ZipFile(io.BytesIO(outer.read(f'{name}/{name}.zip'))) as z:
            m,p=unpack(z)
            assert m['condition']==g.NAMES[int(name[1])] and m['revision']==mod.REV and m['evaluation']==OLD
            if verify and name[1]!='0':
                assert json.loads(z.read('trained.json'))==dict(steps=387,hashes=g.hashes(mod.OUT/name)),name
    return m,p

def tokenizer(mod):
    import transformers as tr
    if mod is g:return g.tokenizer()
    q.check_weights(q.SNAP)
    return tr.AutoTokenizer.from_pretrained(q.MODEL,revision=q.REV,local_files_only=True)

def manifest(name):
    import torch,transformers,peft
    m,_=reference(name)
    assert (m['torch'],m['transformers'],m['peft'])==(str(torch.__version__),transformers.__version__,peft.__version__)
    return dict(name=name,condition=m['condition'],revision=m['revision'],conservative=ARCH[name[0]][2],
                prompts=NEW,runner=sha(Path(__file__)),batch=6,max_new_tokens=512,
                torch=m['torch'],peft=m['peft'],transformers=m['transformers'])

def infer(name,groups):
    import torch
    assert os.environ.get('SLURM_JOB_ID') and torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name(0)
    mod=ARCH[name[0]][0]
    d=OUT/name
    d.mkdir(exist_ok=True)
    once(d/'manifest.json',manifest(name))
    k=int(name[1])
    if k:
        adapter=mod.OUT/name/'adapter'
        if not (d/'adapter').exists():(d/'adapter').symlink_to(adapter.resolve(),target_is_directory=True)
        assert (d/'adapter').resolve()==adapter.resolve()
        once(d/'trained.json',dict(steps=387,hashes=g.hashes(d)))
    mod.predict(tokenizer(mod),groups,d,k)

def combine(prefix,groups):
    reports={}
    files=[]
    for k in range(5):
        name=prefix+str(k)
        _,p=reference(name)
        file=f'{name}/{name}.zip'
        with zipfile.ZipFile(OUT/file) as z:
            m,n=unpack(z)
            assert m==manifest(name)
        reports[name]=g.score(groups,{'conservative':p,'neutral':n})
        for split,r in reports[name].items():print(name,split,r['family']['brier'])
        files.append(file)
    filename=prefix+'-comparison.json'
    once(OUT/filename,reports)
    g.archive(OUT,files+[filename],prefix+'-neutral.zip')

NEW='d682015d7ddcae88570313fbb72f16b8a368067f0eb89628c71401eb5f1810cc'
if __name__=='__main__':
    mode=sys.argv[1]
    groups=prepare() if mode=='check' else load(OUT/'inputs.json')
    assert de.digest(groups)==NEW
    if mode=='check':
        for prefix,(mod,_,_) in ARCH.items():
            tok=tokenizer(mod)
            for split,arm,j,batch in g.batches(groups):
                assert all(mod.render(tok,r['full' if arm=='full' else 'messages']) for r in batch)
            for k in range(5):
                name=prefix+str(k)
                print('Verified',name,manifest(name)['condition'])
    elif mode=='infer':infer(sys.argv[2],groups)
    elif mode=='combine':combine(sys.argv[2],groups)
    elif mode=='pack':
        files=['G-neutral.zip','Q-neutral.zip','G-comparison.json','Q-comparison.json']
        if all((OUT/f).is_file() for f in files):
            g.archive(OUT,files,'neutral-four.zip')
            print(OUT/'neutral-four.zip')
    else:raise ValueError(mode)
