// Frozen inputs from 84a1c61. Use Node 18+ in the e28 directory.
const fs=require('node:fs')
const raw=fs.readFileSync('E28_blind.jsonl')
const {key,sha256}=JSON.parse(fs.readFileSync('E28_key.json','utf8'))
if(require('node:crypto').createHash('sha256').update(raw).digest('hex')!==sha256)throw Error('Input changed')
const rows=raw.toString().trim().split('\n').map(JSON.parse)
// Run node quantitative.cjs in experiments/student_h100/e28. No inference.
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
const answers=rows.flatMap((r,i)=>['base','student'].map(model=>{
 const s=key[r.case].student,reason=r[model==='student'?s:s==='A'?'B':'A'].split('PROBABILITY:')[0].replace(/^RATIONALE:\s*/,'').trim()
 return {id:r.case,model,reason,context:r.context.join('\n'),...data[i][model],family:data[i].family,domain:data[i].domain}
}))

function pct(s){
 return [...s.matchAll(/(?<![\d.])(\d+(?:\.\d+)?)\s*%/g)].map(m=>Number(m[1]))
}
function audit(a){
 const {reason:r,context:c,price,p}=a, start=c.match(/Today is (\d{4}-\d\d-\d\d)/)[1]
 const date=r.match(/((?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d|20\d\d-\d\d-\d\d), (?:leaving|which is) (?:only |approximately |exactly )?(\d+) (days?|weeks?|months?)\b/i)
 let calendar=null
 if(date){
   const days=(Date.parse(date[1].includes('-')?date[1]:date[1]+' 00:00:00 UTC')-Date.parse(start))/86400000
   check(Number.isInteger(days))
   if(days>0){
     const unit=date[3][0],mult={m:30.4375,w:7,d:1}[unit],tolerance={m:31,w:7,d:1}[unit]
     calendar={start,target:date[1],claim:date[2]+' '+date[3],days,flag:Math.abs(days-date[2]*mult)>tolerance}
   }
 }
 const evidence=c.split('The crowd probability for Yes is')[0].replace(/https?:\/\/\S+/g,'')
 const nums=pct(evidence), claims=[...new Set(pct(r))]
 const equal=(x,y)=>Math.abs(x-y)<1e-7
 const unmatched=claims.filter(x=>![...nums,price*100,(1-price)*100,...(p===null?[]:[p*100,(1-p)*100])].some(y=>equal(x,y)))
 const poll=/\bpoll(?:s|ing)?\b/i.test(r)&&/\bpoll(?:s|ing)?\b/i.test(evidence)
 const matchPoll=poll&&p>0&&p<1&&!equal(p,price)&&claims.some(x=>equal(x,p*100))&&nums.some(x=>equal(x,p*100))
 return {calendar,claims,unmatched,poll,matchPoll}
}
for(const a of answers)Object.assign(a,audit(a))

for(const a of answers){
 a.comparisons=[]
 for(const h of a.reason.matchAll(/(?<![\d.%+−-])([+−-]?\d+(?:\.\d+)?)%[^%.]{0,45}?\b(below|above|exceeds?|greater than|less than|higher than|lower than|exceeded by)\b[^%\d+−-]{0,25}([+−-]?\d+(?:\.\d+)?)%/gi)){
   const [x,y]=[h[1],h[3]].map(v=>Number(v.replace('−','-')))
   const lower=/below|less than|lower than|exceeded by/i.test(h[2])
   a.comparisons.push({phrase:h[0],flag:lower?x>=y:x<=y})
 }
}

const summary={}
for(const model of ['base','student']){
 const g=answers.filter(a=>a.model===model)
 const ids=f=>g.filter(f).map(a=>a.id)
 const comps=g.flatMap(a=>a.comparisons)
 summary[model]={n:g.length,dated:ids(a=>a.calendar).length,dateFlags:ids(a=>a.calendar?.flag),
   comparisons:comps.length,comparisonFlags:ids(a=>a.comparisons.some(q=>q.flag)),
   usesPercent:ids(a=>a.claims.length).length,unmatched:ids(a=>a.unmatched.length),
   pollMentions:ids(a=>a.poll).length,pollOverlap:ids(a=>a.matchPoll)}
}

const cases=answers.map(({id,model,calendar,comparisons,unmatched,matchPoll})=>
  ({id,model,calendar,comparisons,unmatched,matchPoll}))
  .filter(a=>a.calendar||a.comparisons.length||a.unmatched.length||a.matchPoll)
console.log(JSON.stringify({summary,cases},null,2))
