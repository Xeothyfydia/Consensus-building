// Frozen inputs from 84a1c61. Use Node 18+ in the e28 directory.
const fs=require('node:fs')
const raw=fs.readFileSync('E28_blind.jsonl')
const {key,sha256}=JSON.parse(fs.readFileSync('E28_key.json','utf8'))
if(require('node:crypto').createHash('sha256').update(raw).digest('hex')!==sha256)throw Error('Input changed')
const rows=raw.toString().trim().split('\n').map(JSON.parse)
// Run node objective.cjs in experiments/student_h100/e28. No inference.
const check = (v) => { if(!v) throw Error('Invalid frozen inputs') }
check(rows.length===499 && new Set(rows.map(r=>key[r.case].id)).size===499)
const data=rows.map(r=>{
  const {student,family,domain}=key[r.case]
  const price=Number(r.context.join('\n').match(/The crowd probability for Yes is (0\.\d+|1\.\d+)/)[1])
  function audit(side){
    const s=r[side].trim()
    const m=s.match(/^RATIONALE:[ \t]*([^\n]+)\n+PROBABILITY: (0(?:\.\d+)?|1(?:\.0+)?|\.\d+)$/)
    const reason=s.split('PROBABILITY:')[0].replace(/^RATIONALE:\s*/,'').trim()
    const words=reason.split(/\s+/).length
    const p=m?Number(m[2]):null
    return {words,over:words>80,format:!!m,price,p}
  }
  return {id:r.case,family,domain,base:audit(student==='A'?'B':'A'),student:audit(student)}
})
let seed=42
function random(){
  seed=(Math.imul(1664525,seed)+1013904223)>>>0
  return seed/2**32
}
const result={}
for(const group of ['all','political','nonpolitical']){
  const subset=data.filter(r=>group==='all'||group===r.domain)
  const fam=[...new Set(subset.map(r=>r.family))].map(f=>subset.filter(r=>r.family===f))
  const totals=fam.map(g=>[g.length,g.filter(r=>r.base.over).length,g.filter(r=>r.student.over).length])
  const boot=[]
  for(let i=0;i<10000;i++){
    let n=0,d=0
    for(const _ of fam){
      const [count,b,s]=totals[Math.floor(random()*fam.length)]
      n+=count
      d+=b-s
    }
    boot.push(100*d/n)
  }
  boot.sort((a,b)=>a-b)
  const entry=result[group]={n:subset.length,families:fam.length,familiesWithBaseOver:totals.filter(t=>t[1]>0).length,
    reductionPP95:[boot[249],boot[9749]]}
  for(const model of ['base','student']){
    const a=subset.map(r=>r[model])
    entry[model]={parsed:a.filter(x=>x.format).length,over:a.filter(x=>x.over).length,
      compliant:a.filter(x=>x.format&&!x.over).length,medianWords:[(a.length-1)>>1,a.length>>1].reduce((v,k)=>v+a.map(x=>x.words).sort((a,b)=>a-b)[k]/2,0)}
  }
}

for(const row of data){
  const i=rows.find(i=>i.case===row.id)
  for(const model of ['base','student']){
    const s=key[row.id].student
    const r=i[model==='student'?s:s==='A'?'B':'A'].split('PROBABILITY:')[0]
    const {p,price:c}=row[model]
    if(p===null)continue
    const hold=/\b(?:no adjustment (?:is )?(?:needed|necessary|warranted|required|justified)|no need to adjust the probability|(?:probability|forecast|price) (?:remains|stays) unchanged|I (?:keep|retain|hold|maintain) the (?:market|crowd)(?:['’]s)? (?:forecast|probability|price|estimate|number|quote|\d+(?:\.\d+)?%))(?=\W|$)/i.test(r)
    const stated=[...r.matchAll(/\bI (?:move from \d+(?:\.\d+)?%\s+to|keep|retain|hold|maintain|raise (?:it|my forecast) to|lower (?:it|my forecast) to) (?:the (?:crowd|market)(?:['’]s)? (?:price (?:of )?)?)?(\d+(?:\.\d+)?)%(?=[.,;\s]|$)/gi)].map(m=>+m[1]/100)
    const up=/\bI (?:raise|increase|lift) (?:the |my )?(?:(?:market|crowd) )?(?:price|forecast|probability|estimate)\b/i.test(r)
    const down=/\bI (?:lower|decrease|reduce|trim|cut) (?:the |my )?(?:(?:market|crowd) )?(?:price|forecast|probability|estimate)\b/i.test(r)
    const tol=.000500001
    Object.assign(row[model],{hold,explicit:!!stated.length,direction:up!==down,holdMismatch:hold&&Math.abs(p-c)>tol,numberMismatch:stated.some(n=>Math.abs(n-p)>tol),directionMismatch:up!==down&&(up?c-p:p-c)>tol})
  }
}
for(const m of ['base','student']){
  result.all[m].screens={}
  for(const label of ['hold','explicit','direction','holdMismatch','numberMismatch','directionMismatch']){
    const hits=data.filter(x=>x[m][label])
    result.all[m].screens[label]=label.endsWith('Mismatch')?hits.map(x=>x.id):hits.length
  }
}
console.log(JSON.stringify(result,null,2))
if(process.argv.includes('--cases'))fs.writeFileSync('objective_cases.json',JSON.stringify(data,null,2),{flag:'wx'})
