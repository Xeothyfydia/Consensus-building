# Used set for batch 3: batch 2's used.json + every event key / family on main (all .json/.jsonl/.zip under experiments/teacher_lora and training_data),
# + titles from batch 2's 40 sources and the 4 named new sources.
import json,re,subprocess,zipfile,io,sys
S=sys.argv[1]
u=json.load(open(S+'/../fb2/used.json'))
keys,fams,titles=set(u['keys']),set(u['families']),set(u['titles'])
KRE=re.compile(r'\b(kalshi:[A-Z0-9][A-Z0-9.\-]+|polymarket:0x[0-9a-f]{64})')
def blobs(path):
    b=subprocess.run(['git','show','origin/main:'+path],capture_output=True).stdout
    if path.endswith('.zip'):
        z=zipfile.ZipFile(io.BytesIO(b))
        for n in z.namelist():
            if n.endswith(('.json','.jsonl')): yield n,z.read(n).decode('utf8','replace')
    else: yield path,b.decode('utf8','replace')
def objs(text):
    try: yield json.loads(text); return
    except Exception: pass
    for l in text.splitlines():
        try: yield json.loads(l)
        except Exception: pass
TK={'question','market_question','title','question_text','question_title'}
def walk(o,take_titles,acc):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,str):
                if k in ('family','event_family','family_id','family_key') and v: acc['f'].add(v)
                if take_titles and k in TK and 8<len(v)<400: acc['t'].add(v)
            walk(v,take_titles,acc)
    elif isinstance(o,list):
        for v in o: walk(v,take_titles,acc)
named={s.split(':',1)[1] for s in u['sources'] if s.startswith('origin/main:')}|{
 'experiments/teacher_lora/fresh_batch_2/candidates.jsonl','experiments/teacher_lora/fresh_batch_2/fresh_batch_2.zip',
 'experiments/teacher_lora/news_training/price_requests.jsonl','experiments/teacher_lora/news_training/news_training.zip'}
files=[l.strip() for l in open(S+'/main_files.txt')]
per={}
for p in files:
    acc={'f':set(),'t':set(),'k':set()}
    for n,t in blobs(p):
        acc['k']|=set(KRE.findall(t))
        for o in objs(t): walk(o,p in named,acc)
    if acc['k']-keys or acc['f']-fams or acc['t']-titles: per[p]=dict(new_keys=len(acc['k']-keys),new_families=len(acc['f']-fams),new_titles=len(acc['t']-titles))
    keys|=acc['k']; fams|=acc['f']; titles|=acc['t']
src=sorted(set(u['sources'])|{'origin/main:'+p for p in files})
json.dump(dict(families=sorted(fams),keys=sorted(keys),titles=sorted(titles),sources=src,added_by_source=per),open(S+'/used3.json','w'),indent=0)
print(len(fams),len(keys),len(titles),len(src))
for p,v in per.items(): print(p,v)
