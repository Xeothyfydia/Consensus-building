"""Matched Gemma 3 teacher x outcome-feedback experiment."""
import json, os, sys, zipfile, re
from pathlib import Path
from collections import Counter
from decimal import Decimal

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'feedback'))
import study as st
import routed as rt
from routed import load, sha, once, de, v

REV='093f9f388b31de276ce2de164bdc2081324b9767'
NAMES=['base','original','original_feedback','revised','revised_feedback']
ROOT=Path(os.environ.get('FORECAST_SCRATCH','/tmp'))
OUT=ROOT/'gemma-4b-v1'
SNAP=ROOT/'hf-cache/hub/models--google--gemma-3-4b-it/snapshots'/REV

def data():
    old,_,_=st.data()
    rows=st.cohort()[0]
    assert sha(D/'fresh.json')=='52ddf8c527d1f229e7cc9ca7c036e6209d234c2bed717493c155bba959ee926e'
    new=load(D/'fresh.json')
    assert len(new)==2061 and set(new)=={r['checkpoint_id'] for r in rows}
    labels=load(st.HERE/'train_labels_DO_NOT_PROMPT.json')
    sets=[[] for _ in NAMES]
    for r,(messages,target,extra) in zip(rows,old,strict=True):
        for k,t in [(1,target),(3,new[r['checkpoint_id']])]:
            p=Decimal(t.split('PROBABILITY:')[-1].strip())
            assert v.parse(t,True)==float(p) and t.startswith('RATIONALE:')
            label=st.verdict(Decimal(str(r['crowd_probability'])),p,labels[r['event_key']])
            if k==1: assert extra==((st.QUESTION,label) if label else None)
            sets[k].append((messages,t,None))
            sets[k+1].append((messages,t,label))
    for k in [2,4]:print(NAMES[k],Counter(x[2] or 'HOLD' for x in sets[k]))
    groups=rt.inputs()
    val={r['id']:r for r in rt.pair.inputs()}
    test={r['id']:r for r in de.prepare() if r['cohort']=='primary'}
    seen={r['family'] for r in rows}
    for key,g in groups.items():
        families={r['family'] for r in g}
        assert not families&seen
        seen.update(families)
        for r in g:
            if key=='validation':
                src=val[r['id']]
                r['repeat']=bool(src['repeated'])
                r['full']=src['variants']['full']
            else:
                src=test[r['id']]
                r['repeat']=src['route']=='removed'
                r['full']=src['other'] if r['repeat'] else src['original']
            assert (r['full']!=r['messages'])==r['repeat']
        assert (len(g),len(families),sum(r['repeat'] for r in g))==(
            (324,30,221) if key=='validation' else (149,34,103))
    return sets,groups

def render(tok,msgs):
    s,u=msgs
    assert (s['role'],u['role'])==('system','user')
    return tok.apply_chat_template([dict(role='user',content=s['content']+'\n\n'+u['content'])],
                                   tokenize=False,add_generation_prompt=True)

def encode(tok,example):
    msgs,target,label=example
    def tokens(s):return tok(s,add_special_tokens=False).input_ids
    ids=tokens(render(tok,msgs))
    eot=tok.convert_tokens_to_ids('<end_of_turn>')
    answer=tokens(target)+[eot]
    labels=[-100]*len(ids)+answer
    ids+=answer
    if label:
        follow=tokens('\n<start_of_turn>user\n'+st.QUESTION+'<end_of_turn>\n<start_of_turn>model\n')
        outcome=tokens(label)+[eot]
        ids+=follow+outcome
        labels+=[-100]*len(follow)+outcome
    assert ids[0]==tok.bos_token_id and len(ids)==len(labels) and ids.count(eot)==(4 if label else 2)
    return dict(input_ids=ids,labels=labels)

def batches(groups):
    for key,g in groups.items():
        for arm in ['full','E09R']:
            rows=[r for r in g if arm=='full' or r['repeat']]
            for j in range(0,len(rows),6):
                yield key,arm,j,rows[j:j+6]

def capped(c,p):
    m=.20*c*(1-c)
    return None if p is None else min(c+m,max(c-m,p))

def score(groups,preds):
    result={}
    for key,g in groups.items():
        arms={}
        for model,outputs in preds.items():
            for arm in ['full','E09R']:
                name=model+'_'+arm
                a=outputs[key][arm]
                assert set(a)=={r['id'] for r in g}
                arms[name]=a
                arms[name+'_cap5']={r['id']:dict(x,probability=capped(r['crowd'],x['probability']))
                    for r in g for x in [a[r['id']]]}
        labels=load(v.HERE/'validation_labels_DO_NOT_PROMPT.json' if key=='validation' else de.b.D/'outcomes.json')
        result[key]=rt.score(g,arms,labels)
    return result

def tokenizer():
    import transformers as tr
    assert load(SNAP/'config.json')['architectures']==['Gemma3ForConditionalGeneration']
    index=load(SNAP/'model.safetensors.index.json')
    shards=set(index['weight_map'].values())
    assert len(shards)==2 and sum((SNAP/f).stat().st_size for f in shards)>8_000_000_000
    from safetensors import safe_open
    for f in shards:
        with safe_open(SNAP/f,framework='pt',device='cpu') as h:
            assert set(h.keys())=={k for k,val in index['weight_map'].items() if val==f}
    tok=tr.AutoTokenizer.from_pretrained(SNAP,local_files_only=True)
    assert tok.convert_tokens_to_ids('<end_of_turn>') not in [None,tok.unk_token_id]
    return tok

def model():
    import torch
    from transformers import Gemma3ForConditionalGeneration
    return Gemma3ForConditionalGeneration.from_pretrained(SNAP,dtype=torch.bfloat16,local_files_only=True)

def train(tok,examples,d):
    import torch,transformers as tr,peft
    tr.set_seed(42)
    base=model()
    base.config.text_config.use_cache=False
    pattern=r'.*language_model\.layers\.\d+\.self_attn\.(q_proj|v_proj)'
    assert sum(bool(re.fullmatch(pattern,n)) for n,_ in base.named_modules())==2*base.config.text_config.num_hidden_layers
    net=peft.get_peft_model(base,peft.LoraConfig(task_type='CAUSAL_LM',r=16,lora_alpha=32,
        lora_dropout=.05,target_modules=pattern))
    net.print_trainable_parameters()
    items=[encode(tok,x) for x in examples]
    pad=tr.DataCollatorForSeq2Seq(tok,pad_to_multiple_of=8)
    def collate(batch):
        x=pad(batch)
        x['token_type_ids']=torch.zeros_like(x['input_ids'])
        return x
    args=tr.TrainingArguments(output_dir=str(d),num_train_epochs=3,per_device_train_batch_size=2,
        gradient_accumulation_steps=8,learning_rate=1e-4,weight_decay=0,bf16=True,
        gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},
        save_strategy='steps',save_steps=25,save_total_limit=3,logging_steps=10,report_to='none',seed=42)
    trainer=tr.Trainer(model=net,args=args,train_dataset=items,data_collator=collate)
    # Gemma 3 in Transformers 5.5.4 computes a mean loss internally.
    trainer.model_accepts_loss_kwargs=False
    complete=[p for p in d.glob('checkpoint-*') if all((p/f).is_file() for f in
        ['trainer_state.json','optimizer.pt','scheduler.pt','adapter_model.safetensors','rng_state.pth'])]
    last=max(complete,key=lambda p:int(p.name.split('-')[-1]),default=None)
    trainer.train(resume_from_checkpoint=str(last) if last else None)
    assert trainer.state.global_step==trainer.state.max_steps==387
    trainer.save_model(str(d/'adapter'))
    once(d/'trained.json',dict(steps=387,hashes=hashes(d)))

def hashes(d):
    return {f:sha(d/'adapter'/f) for f in ['adapter_model.safetensors','adapter_config.json']}

def predict(tok,groups,d,k):
    import torch,peft
    if k:assert load(d/'trained.json')==dict(steps=387,hashes=hashes(d))
    net=model()
    if k:net=peft.PeftModel.from_pretrained(net,d/'adapter')
    net.to('cuda').eval()
    tok.padding_side='left'
    stops=sorted({tok.eos_token_id,tok.convert_tokens_to_ids('<end_of_turn>')})
    preds={key:{'full':{},'E09R':{}} for key in groups}
    count=0
    for key,arm,j,batch in batches(groups):
        f=d/f'{key}-{arm}-{j}.json'
        if not f.exists():
            text=[render(tok,r['full' if arm=='full' else 'messages']) for r in batch]
            x=tok(text,padding=True,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
            with torch.inference_mode():
                seq=net.generate(**x,do_sample=False,max_new_tokens=512,eos_token_id=stops,pad_token_id=tok.pad_token_id)
            output=[]
            for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                answer=tok.decode(ids,skip_special_tokens=True)
                ended=bool(set(stops).intersection(ids))
                output.append(dict(id=r['id'],answer=answer,cutoff=not ended,probability=v.parse(answer,ended)))
            once(f,output)
        for r,a in zip(batch,load(f),strict=True):
            assert a['id']==r['id'] and a['probability']==v.parse(a['answer'],not a['cutoff'])
            preds[key][arm][r['id']]=a
            if not r['repeat']:preds[key]['E09R'][r['id']]=a
        count+=len(batch)
        print(key,arm,count,'/ 797 saved')
    assert count==797
    once(d/'predictions.json',preds)
    files=['manifest.json','predictions.json']+(['trained.json'] if k else [])
    once(d/'freeze.json',{f:sha(d/f) for f in files})
    report=score(groups,{f'G{k}':preds})
    once(d/'scores.json',report)
    archive(d,files+['freeze.json','scores.json'],f'G{k}.zip')
    for key,x in report.items(): print(key,x['family']['brier'])

def archive(d,files,name):
    tmp=d/(name+'.tmp')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files:z.write(d/f,f)
    with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
    tmp.replace(d/name)

def main():
    if not __debug__: raise RuntimeError('Enable assertions')
    mode=sys.argv[1]
    sets,groups=data()
    if mode=='test':
        assert sum(len(b) for *_,b in batches(groups))==797
        assert capped(.5,.51)==.51 and capped(.5,.99)==.55 and abs(capped(.01,.99)-.01198)<1e-12
        assert capped(.8,None) is None and capped(1,0)==1
        dummy={key:{a:{r['id']:dict(probability=None,cutoff=True) for r in rows}
                   for a in ['full','E09R']} for key,rows in groups.items()}
        for key,result in score(groups,{'G0':dummy}).items():
            assert all(x==[0,0,0] for x in result['family']['gain95'].values())
            print(key,result['family']['brier'])
        print('CPU checks passed')
        return
    if mode=='combine':
        models={}
        for k in range(5):
            d=OUT/f'G{k}'
            with zipfile.ZipFile(d/f'G{k}.zip') as z:
                assert z.testzip() is None
                for f,h in load(d/'freeze.json').items():
                    assert sha(d/f)==h and z.read(f)==(d/f).read_bytes()
            models[d.name]=load(d/'predictions.json')
        result=score(groups,models)
        once(OUT/'comparison.json',result)
        archive(OUT,['comparison.json']+[f'G{k}/G{k}.zip' for k in range(5)],'gemma-four.zip')
        print(OUT/'gemma-four.zip')
        return
    import torch,transformers as tr,peft
    tok=tokenizer()
    if mode=='check':
        for k in [2,4]:
            lengths=[len(encode(tok,x)['input_ids']) for x in sets[k]]
            print(NAMES[k],'maximum training tokens',max(lengths))
            assert max(lengths)<=tr.AutoConfig.from_pretrained(SNAP,local_files_only=True).text_config.max_position_embeddings
        print('Gemma cache, chat template, labels and evaluation cohorts verified.')
        return
    k=int(sys.argv[2])
    assert mode in ['train','evaluate'] and 0<=k<=4
    assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name(0)
    d=OUT/f'G{k}'
    d.mkdir(exist_ok=True,parents=True)
    once(d/'manifest.json',dict(condition=NAMES[k],revision=REV,code=sha(Path(__file__)),
        train=de.digest(sets[k]),evaluation=de.digest(groups),torch=str(torch.__version__),
        transformers=tr.__version__,peft=peft.__version__,batch=6,max_new_tokens=512,seed=42))
    if mode=='train':
        if k and not (d/'trained.json').exists():train(tok,sets[k],d)
    else:predict(tok,groups,d,k)

if __name__=='__main__':main()
