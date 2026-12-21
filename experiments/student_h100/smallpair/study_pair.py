"""Matched conservative and neutral forecasting for two additional architectures."""
import sys, os, json, zipfile, fcntl, copy
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'neutral4'))
import compare as prior
from compare import g, q, v, de, load, once, sha
if not __debug__:raise RuntimeError("Do not disable assertions")
ROOT=g.ROOT/'small-pair-v1'
MODELS={'S':('Qwen/Qwen3.5-0.8B','2fc06364715b967f1860aea9cf38778875588b17'),
        'L':('meta-llama/Llama-3.2-3B-Instruct','0cb88a4f764b7a12671c53f0838cd831a0843b95')}
def inputs():
    sets,groups=g.data()
    assert de.digest(groups)==prior.OLD
    neutral=copy.deepcopy(groups)
    for rows in neutral.values():
        for r in rows:
            for field in ('messages','full'):
                r[field]=prior.neutral(r[field],r['crowd'],field=='messages' and r['repeat'])
    assert de.digest(neutral)==prior.NEW
    return sets,dict(conservative=groups,neutral=neutral)

def cache(a):
    from huggingface_hub import snapshot_download
    import transformers as tr
    from safetensors import safe_open
    name,rev=MODELS[a]
    args=dict(repo_id=name,revision=rev,cache_dir=str(g.ROOT/'hf-cache/hub'),
              allow_patterns=['*.json','*.jinja','*.safetensors','merges.txt'],ignore_patterns=['original/*'],max_workers=2)
    def verify(path):
        index=load(path/'model.safetensors.index.json')
        for f in set(index['weight_map'].values()):
            with safe_open(path/f,framework='pt',device='cpu') as h:
                assert set(h.keys())=={k for k,x in index['weight_map'].items() if x==f}
        return path
    try:path=verify(Path(snapshot_download(**args,local_files_only=True)))
    except Exception:path=verify(Path(snapshot_download(**args)))
    assert path.name==rev
    return path

def render(tok,a,msgs):
    if a=='S':return q.render(tok,msgs)
    from datetime import date
    day=date.fromisoformat(msgs[1]['content'].split('Today is ',1)[1][:10])
    return tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True,date_string=day.strftime('%d %b %Y'))

def encode(tok,a,example):
    msgs,text,label=example
    prompt=render(tok,a,msgs)
    ids=lambda s:tok(s,add_special_tokens=False).input_ids
    start=ids(prompt)
    end=tok.convert_tokens_to_ids('<|im_end|>' if a=='S' else '<|eot_id|>')
    assert end is not None and end!=tok.unk_token_id
    answer=ids(text)+[end]
    item=dict(input_ids=start+answer,labels=[-100]*len(start)+answer)
    if label:
        if a=='S':g.st.train.append_feedback(tok,item,g.st.QUESTION,label)
        else:
            follow=msgs+[dict(role='assistant',content=text.strip()),dict(role='user',content=g.st.QUESTION)]
            extended=render(tok,a,follow)
            first=prompt+text.strip()+'<|eot_id|>'
            assert extended.startswith(first)
            extra=ids(extended[len(first):])
            target=ids(label)+[end]
            item['input_ids']+=extra+target
            item['labels']+=[-100]*len(extra)+target
    assert len(item['labels'])==len(item['input_ids'])
    return item

def tokenizer(path):
    from transformers import AutoTokenizer
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True)
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    return tok

def check(a,sets,packs):
    import transformers as tr
    path=cache(a)
    tok=tokenizer(path)
    limit=tr.AutoConfig.from_pretrained(path).get_text_config().max_position_embeddings
    for k in [2,4]:
        longest=max(len(encode(tok,a,e)['input_ids']) for e in sets[k])
        print(a,g.NAMES[k],longest,'training tokens')
        assert longest<=limit
    for group in packs.values():
        for _,arm,_,batch in g.batches(group):
            for r in batch:
                msg=r['full' if arm=='full' else 'messages']
                assert len(tok(render(tok,a,msg),add_special_tokens=False).input_ids)+512<=limit
    print('Verified',path)
    once(ROOT/(a+'-cache.json'),str(path))

def model(a,path):
    import torch,transformers as tr
    cls=tr.AutoModelForCausalLM if a=='L' else tr.AutoModelForImageTextToText
    return cls.from_pretrained(path,local_files_only=True,dtype=torch.bfloat16)

def train(a,path,d,examples,tok):
    if (d/'trained.json').exists():return
    if a=='S':
        g.st.train.run(q.SimpleNamespace(output=d.parent,teacher=d.name),
                       examples=q.examples_for_training(examples),model_id=str(path),revision=None)
        assert (d/'complete').read_text().strip()=='387 steps'
    else:
        import torch,peft,transformers as tr
        tr.set_seed(42)
        base=model(a,path)
        base.config.use_cache=False
        net=peft.get_peft_model(base,peft.LoraConfig(task_type='CAUSAL_LM',r=16,lora_alpha=32,
                      lora_dropout=.05,target_modules=['q_proj','v_proj']))
        items=[encode(tok,a,x) for x in examples]
        args=tr.TrainingArguments(output_dir=str(d),num_train_epochs=3,per_device_train_batch_size=2,
            gradient_accumulation_steps=8,learning_rate=1e-4,weight_decay=0,bf16=True,
            gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},
            save_strategy='steps',save_steps=25,save_total_limit=3,logging_steps=10,report_to='none',seed=42)
        trainer=tr.Trainer(model=net,args=args,train_dataset=items,
                 data_collator=tr.DataCollatorForSeq2Seq(tok,pad_to_multiple_of=8))
        saved=[p for p in d.glob('checkpoint-*') if all((p/f).is_file() for f in
               ['trainer_state.json','optimizer.pt','scheduler.pt','adapter_model.safetensors','rng_state.pth'])]
        last=max(saved,key=lambda p:int(p.name.split('-')[-1]),default=None)
        trainer.train(resume_from_checkpoint=str(last) if last else None)
        assert trainer.state.global_step==387
        trainer.save_model(str(d/'adapter'))
    once(d/'trained.json',dict(steps=387,hashes=g.hashes(d)))

def predict(a,tok,net,packs,d):
    import torch
    tok.padding_side='left'
    eos=net.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    stops.add(tok.convert_tokens_to_ids('<|eot_id|>' if a=='L' else '<|im_end|>'))
    assert None not in stops
    preds={};count=0
    for style,groups in packs.items():
        for split,arm,j,batch in g.batches(groups):
            values=preds.setdefault(split,{}).setdefault(style,{'full':{},'E09R':{}})
            f=d/f'{style}-{split}-{arm}-{j}.json'
            if not f.exists():
                text=[render(tok,a,r['full' if arm=='full' else 'messages']) for r in batch]
                x=tok(text,padding=True,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
                with torch.inference_mode():
                    seq=net.generate(**x,do_sample=False,max_new_tokens=512,eos_token_id=sorted(stops),pad_token_id=tok.pad_token_id)
                output=[]
                for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                    answer=tok.decode(ids,skip_special_tokens=True)
                    ended=bool(stops.intersection(ids))
                    output.append(dict(id=r['id'],answer=answer,cutoff=not ended,probability=v.parse(answer,ended)))
                once(f,output)
            for r,x in zip(batch,load(f),strict=True):
                assert x['id']==r['id'] and x['probability']==v.parse(x['answer'],not x['cutoff'])
                values[arm][r['id']]=x
                if not r['repeat']:values['E09R'][r['id']]=x
            count+=len(batch)
            print(d.name,style,split,arm,count,'/1594 saved')
    assert count==1594
    return preds

def scores(groups,pred):
    arms={style:{s:x[style] for s,x in pred.items()} for style in ('conservative','neutral')}
    return g.score(groups,arms)

def combine():
    with open(ROOT/'combine.lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        for a in MODELS:
            files=[f'{a}{k}/{a}{k}.zip' for k in range(5)]
            if not all((ROOT/f).exists() for f in files):continue
            summary={}
            for f in files:
                with zipfile.ZipFile(ROOT/f) as z:
                    prior.unpack(z)
                    summary[f[:2]]=json.loads(z.read('scores.json'))
            once(ROOT/(a+'-scores.json'),summary)
            g.archive(ROOT,files+[a+'-scores.json'],a+'-results.zip')
        if all((ROOT/(a+'-results.zip')).is_file() for a in MODELS):
            g.archive(ROOT,[a+'-results.zip' for a in MODELS],'small-pair.zip')

def execute(name,sets,packs):
    import torch,peft,transformers as tr,gc
    assert os.environ.get('SLURM_JOB_ID') and torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
    a,k=name[0],int(name[1]);d=ROOT/name;d.mkdir(exist_ok=True)
    path=Path(load(ROOT/(a+'-cache.json')))
    assert path.name==MODELS[a][1]
    once(d/'manifest.json',dict(model=MODELS[a][0],revision=path.name,condition=g.NAMES[k],
            train=de.digest(sets[k]),evaluation=[prior.OLD,prior.NEW],torch=str(torch.__version__),
            transformers=tr.__version__,peft=peft.__version__,code=sha(Path(__file__)),seed=42,batch=6,max_new_tokens=512))
    tok=tokenizer(path)
    if k:
        train(a,path,d,sets[k],tok)
        gc.collect();torch.cuda.empty_cache()
        assert load(d/'trained.json')==dict(steps=387,hashes=g.hashes(d))
    net=model(a,path)
    if k:net=peft.PeftModel.from_pretrained(net,d/'adapter')
    net.to('cuda').eval()
    preds=predict(a,tok,net,packs,d)
    once(d/'predictions.json',preds)
    files=['manifest.json','predictions.json']+(['trained.json'] if k else [])
    once(d/'freeze.json',{f:sha(d/f) for f in files})
    report=scores(packs['conservative'],preds)
    once(d/'scores.json',report)
    g.archive(d,files+['freeze.json','scores.json'],name+'.zip')
    for split,r in report.items():print(name,split,r['family']['brier'])
    combine()

if __name__=='__main__':
    ROOT.mkdir(exist_ok=True,parents=True)
    mode=sys.argv[1]
    if mode=='combine':combine()
    elif mode=='check':
        sets,packs=inputs()
        success=[]
        for a in sys.argv[2]:
            try:check(a,sets,packs)
            except Exception as ex:
                print(MODELS[a][0],'preflight failed:',type(ex).__name__,str(ex)[:400],file=sys.stderr)
                continue
            success.append(a)
        Path(sys.argv[3]).write_text(''.join(success))
        if not success:sys.exit(1)
    elif mode=='run':execute(sys.argv[2],*inputs())
    else:raise ValueError(mode)
