const cache=new Map(), queue=[]
let busy=0
// Office studies show the Atelier concept design (same shell and camera keys as the brochure model)
const designed=['proposed-full-floor','office-01','office-02','office-03','office-04']
export const registry=Object.fromEntries(['exterior','lobby','ground-floor','typical-floor','ninth-floor',...designed].map(id=>{const base=designed.includes(id)?'/assets/designs/'+id+'-atelier':'/assets/'+id;return [id,{glb:base+'.glb',json:base+'.json'}]}))
function pump(){
 while(busy<2&&queue.length){busy++;const job=queue.shift()
 ;(async()=>{for(let i=0;i<2;i++)try{
 const r=await fetch(job.url,{signal:AbortSignal.timeout(14000)})
 if(!r.ok)throw Error('Resource unavailable')
 job.resolve(job.url.endsWith('json')?await r.json():await r.arrayBuffer())
 while(cache.size>4){const first=[...cache].find(([,v])=>v.done);if(!first)break;cache.delete(first[0])}
 return
 }catch(error){if(i){cache.delete(job.url);job.reject(error)}}
 })().finally(()=>{job.done=true;busy--;pump()})
 }
}
export function read(id,ext='glb',priority=2){
 const url=registry[id][ext]
 let job=cache.get(url)
 if(!job){job={priority,url};job.promise=new Promise((resolve,reject)=>Object.assign(job,{resolve,reject}));cache.set(url,job);queue.push(job)}
 job.priority=Math.max(priority,job.priority);queue.sort((a,b)=>b.priority-a.priority);pump();return job.promise
}
export function prefetch(id){if(registry[id]&&!navigator.connection?.saveData&&!document.hidden&&!navigator.connection?.effectiveType?.includes('2g'))read(id,'glb',0).catch(()=>{})}
export function prepare(){
 const shell=document.querySelector('#opening')
 if(!shell)return
 const finish=()=>{shell.classList.add('gone');try{sessionStorage.setItem('seen','1')}catch{}}
 shell.querySelector('button').onclick=finish; shell.querySelector('a').onclick=finish
 addEventListener('scroll',finish,{once:true})
 const ready=Promise.allSettled([document.fonts.ready,...[...document.querySelectorAll('#opening img,.tower')].map(i=>i.decode()),new Promise(resolve=>{
 const host=document.querySelector('#live')
 if(host.classList.contains('ready')||host.dataset.state==='fallback')return resolve()
 host.addEventListener('frame',resolve,{once:true})
 })])
 Promise.race([Promise.all([ready,new Promise(r=>setTimeout(r,1750))]),new Promise(r=>setTimeout(r,4400))]).then(finish)
}

