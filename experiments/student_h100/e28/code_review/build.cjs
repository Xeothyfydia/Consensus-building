// From the e28 directory: node code_review/build.cjs /path/to/new-folder
const fs=require('node:fs'),crypto=require('node:crypto')
const {rows,requests,digest}=require('../claude.cjs')
const dir=process.argv[2]
fs.mkdirSync(dir)
fs.mkdirSync(dir+'/packets')
const hash=s=>crypto.createHash('sha256').update(s).digest('hex')
const tasks={}
for(const group of [rows.slice(0,2),rows.slice(2)]){
 const q=requests(group,'offline').map(r=>({name:hash('E28C:'+r.custom_id).slice(0,16),r}))
 for(const {name,r} of q.sort((a,b)=>a.name.localeCompare(b.name))){
   const s=r.params.messages[0].content
   fs.writeFileSync(dir+'/packets/'+name+'.txt',s,{flag:'wx'})
   tasks[name]={id:r.custom_id,sha256:hash(s)}
 }
}
fs.writeFileSync(dir+'/manifest.json',JSON.stringify({input:digest,tasks}))
for(const f of ['review.py','PROMPT.md'])fs.copyFileSync(__dirname+'/'+f,dir+'/'+f)
