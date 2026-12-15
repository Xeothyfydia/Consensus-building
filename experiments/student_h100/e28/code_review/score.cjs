// Offline only, after ratings are frozen. Run from the e28 directory.
const fs=require('node:fs'),{rows,digest,analyze}=require('../claude.cjs')
const result=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),k=require('../E28_key.json')
if(result.protocol!=='E28C-interactive-v1'||result.sha256!==digest||k.sha256!==digest||Object.keys(result.ratings).length!==998) throw Error('Invalid export')
for(const row of rows)for(const o of ['AB','BA']){
 const r=result.ratings[row.case+'_'+o]
 if(!r||!r.note||![r.A,r.B].every(s=>/^[012][012X][012]{5}$/.test(s))||r.A.includes('X')!==r.B.includes('X'))throw Error(row.case)
}
console.log(JSON.stringify({model:result.model,report:analyze(result.ratings,k.key)},null,2))
