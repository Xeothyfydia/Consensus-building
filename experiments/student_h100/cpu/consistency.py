"""E32: frozen ratings plus a narrow high-specificity text screen."""
from transfer import inputs, clusters, HERE, np, json
import re
from decimal import Decimal

root=HERE.parent/'e28'
def read(name): return json.loads((root/name).read_text())

def pairs():
    g,y,p,parsed=inputs()
    key=read('E28_key.json')['key']
    ratings={k:r for part in ('pilot','remaining') for k,r in read(f'E28_Codex_{part}.json')['ratings'].items()}
    blind={r['case']:r for r in map(json.loads,(root/'E28_blind.jsonl').read_text().splitlines())}
    byid={v['id']:k for k,v in key.items()}
    assert len(byid)==len(ratings)==len(blind)==499
    result={}
    for model in ['base','student']:
        cases=[]
        for i,r in enumerate(g):
            if not parsed[i]: continue
            k=byid[r['checkpoint_id']]
            s=key[k]['student']
            side=s if model=='student' else 'AB'.replace(s,'')
            score=ratings[k][side]
            text=blind[k][side]
            answer=float(text.rsplit('PROBABILITY:',1)[1].strip())
            assert answer==p[model][i]
            q=p['crowd'][i]
            shown=float(re.search(r'The crowd probability for Yes is (0\.\d+)',r['messages'][1]['content'])[1])
            d=float(100*(Decimal(str(answer))-Decimal(str(q))))
            cases.append(dict(case=k,model=model,family=r['family'],domain=r['domain'],score=int(score[5]),
                quality=np.mean([int(a) for a in score if a!='X'])*50,
                without_consistency=np.mean([int(a) for j,a in enumerate(score) if j!=5 and a!='X'])*50,
                delta=d,shown=shown,answer=answer,gain=(q-y[i])**2-(answer-y[i])**2,
                text=text.rsplit('PROBABILITY:',1)[0].strip()))
        result[model]=cases
    return result

def ci(w,ix,x):
    rep=(w@np.bincount(ix,weights=x))/(w@np.bincount(ix))
    return ' '.join(f'{a:+.5f}' for a in (np.mean(x),*np.quantile(rep,[.025,.975])))

hold=re.compile(r"\b(?:no (?:further )?adjustment (?:is )?(?:needed|necessary|required|warranted)|no (?:specific |clear )?reason (?:exists )?to adjust|no need to adjust|I (?:keep|retain|hold|maintain) (?:the )?(?:market|crowd)(?:[’']s)?(?: price| probability| forecast| estimate| number| at| of| [0-9]|[.]))",re.I)
def screen(r):
    return abs(r['answer']-r['shown'])>=.01-1e-10 and bool(hold.search(r['text']))

if __name__=='__main__':
    data=pairs()
    w,ix=clusters([r['family'] for r in data['base']])
    for model,group in data.items():
        print(model,'n, rubric 0/1/2, mean, Brier gain vs crowd')
        for name,rr in [('all',group),('hold',[r for r in group if not r['delta']]),('move',[r for r in group if r['delta']]),
                        ('screen',[r for r in group if screen(r)])]+[(f'score{j}',[r for r in group if r['score']==j]) for j in range(3)]:
            if rr:
                s=[r['score'] for r in rr]
                print(name,len(rr),*np.bincount(s,minlength=3),round(np.mean(s),5),round(np.mean([r['gain'] for r in rr]),6))
        print('screen IDs',*[r['case'] for r in group if screen(r)])
    print('student minus base with family 95% intervals')
    for name,fn in [('zero',lambda r:r['score']==0),('partial',lambda r:r['score']==1),('full',lambda r:r['score']==2),
                    ('mean',lambda r:r['score']),('screen',screen)]:
        b,s=[np.array(list(map(fn,group)),float) for group in data.values()]
        print(name,ci(w,ix,s-b))
