"""Qwen 3.5 4B matched replication, using E18 training and Gemma cohorts."""
import sys, os, zipfile
from pathlib import Path
from types import SimpleNamespace

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'gemma'))
import gemma_four as shared
from gemma_four import (NAMES,ROOT,data,score,archive,batches,capped,load,sha,
                        once,de,v,hashes,st)
from experiment import MODEL,REV,check_weights

OUT=ROOT/'qwen-four-v1'
SNAP=ROOT/'hf-cache/hub/models--Qwen--Qwen3.5-4B/snapshots'/REV

def examples_for_training(items):
    return [(m,t,(st.QUESTION,label) if label else None) for m,t,label in items]

def train(items,d):
    st.train.run(SimpleNamespace(output=d.parent,teacher=d.name),
                 examples=examples_for_training(items),model_id=MODEL,revision=REV)
    assert (d/'complete').read_text().strip()=='387 steps'
    once(d/'trained.json',dict(steps=387,hashes=hashes(d)))

def render(tok,messages):
    return tok.apply_chat_template(messages,tokenize=False,enable_thinking=False,add_generation_prompt=True)

def check(tok,sets,tr):
    check_weights(SNAP)
    cfg=tr.AutoConfig.from_pretrained(SNAP,local_files_only=True)
    eos=tok.convert_tokens_to_ids('<|im_end|>')
    assert eos not in (None,tok.unk_token_id)
    for k in [2,4]:
        longest=0
        for msgs,t,extra in examples_for_training(sets[k]):
            prompt=tok(render(tok,msgs),add_special_tokens=False).input_ids
            answer=tok(t,add_special_tokens=False).input_ids+[eos]
            item=dict(input_ids=prompt+answer,labels=[-100]*len(prompt)+answer)
            if extra:st.train.append_feedback(tok,item,*extra)
            assert len(item['labels'])==len(item['input_ids'])
            longest=max(longest,len(item['input_ids']))
        print(NAMES[k],'maximum training tokens',longest)
        assert longest<=cfg.get_text_config().max_position_embeddings
    print('Qwen offline cache and matched cohorts verified.')

def model():
    import torch
    from transformers import AutoModelForImageTextToText
    return AutoModelForImageTextToText.from_pretrained(MODEL,revision=REV,local_files_only=True,dtype=torch.bfloat16)

def predict(tok,groups,d,k):
    import torch,peft
    if k:assert load(d/'trained.json')==dict(steps=387,hashes=hashes(d))
    net=model()
    if k:net=peft.PeftModel.from_pretrained(net,d/'adapter')
    net.to('cuda').eval()
    tok.padding_side='left'
    eos=net.generation_config.eos_token_id
    stops=eos if isinstance(eos,list) else [eos]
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
    report=score(groups,{f'Q{k}':preds})
    once(d/'scores.json',report)
    archive(d,files+['freeze.json','scores.json'],f'Q{k}.zip')
    for key,x in report.items(): print(key,x['family']['brier'])

def main():
    if not __debug__: raise RuntimeError('Enable assertions')
    mode=sys.argv[1]
    sets,groups=data()
    if mode=='test':
        assert len(examples_for_training(sets[1]))==2061
        assert [sum(extra is not None for m,t,extra in examples_for_training(g)) for g in sets]==[0,0,985,0,1948]
        assert st.train.run and SNAP.name=='851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a'
        assert sum(len(b) for *_,b in batches(groups))==797
        assert capped(.5,.51)==.51 and capped(.5,.99)==.55 and abs(capped(.01,.99)-.01198)<1e-12
        assert capped(.8,None) is None and capped(1,0)==1
        dummy={key:{a:{r['id']:dict(probability=None,cutoff=True) for r in rows}
                   for a in ['full','E09R']} for key,rows in groups.items()}
        for key,result in score(groups,{'Q0':dummy}).items():
            assert all(x==[0,0,0] for x in result['family']['gain95'].values())
            print(key,result['family']['brier'])
        print('CPU checks passed')
        return
    if mode=='combine':
        models={}
        for k in range(5):
            d=OUT/f'Q{k}'
            with zipfile.ZipFile(d/f'Q{k}.zip') as z:
                assert z.testzip() is None
                for f,h in load(d/'freeze.json').items():
                    assert sha(d/f)==h and z.read(f)==(d/f).read_bytes()
            models[d.name]=load(d/'predictions.json')
        result=score(groups,models)
        once(OUT/'comparison.json',result)
        archive(OUT,['comparison.json']+[f'Q{k}/Q{k}.zip' for k in range(5)],'qwen-four.zip')
        print(OUT/'qwen-four.zip')
        return
    import torch,transformers as tr,peft

    tok=tr.AutoTokenizer.from_pretrained(MODEL,revision=REV,local_files_only=True)
    if mode=='check':
        check(tok,sets,tr)
        return
    k=int(sys.argv[2])
    assert mode in ['train','evaluate'] and 0<=k<=4
    assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name(0)
    d=OUT/f'Q{k}'
    d.mkdir(exist_ok=True,parents=True)
    once(d/'manifest.json',dict(condition=NAMES[k],revision=REV,model=MODEL,code=[sha(Path(x)) for x in (__file__,shared.__file__,st.train.__file__)],
        train=de.digest(sets[k]),evaluation=de.digest(groups),torch=str(torch.__version__),
        transformers=tr.__version__,peft=peft.__version__,batch=6,max_new_tokens=512,seed=42))
    if mode=='train':
        if k and not (d/'trained.json').exists():train(sets[k],d)
    else:predict(tok,groups,d,k)

if __name__=='__main__':main()
