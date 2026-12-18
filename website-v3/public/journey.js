function boot(){
const el=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,light=reduce||navigator.connection?.saveData||navigator.deviceMemory<=2
if(!el('dialog'))return
const rail=el('.spine')
el('#menu').onclick=()=>{el('dialog').showModal();if(!reduce&&window.gsap)gsap.fromTo('#directory section',{y:32,opacity:0},{y:0,opacity:1,stagger:.06,duration:.44})}
function tone(){rail.classList.toggle('inked',scrollY>innerHeight*.6)}
addEventListener('scroll',tone,{passive:true});tone()
if(!reduce&&window.gsap)for(const a of all('.spine nav a,.reserve span')){
 a.onpointerenter=()=>gsap.to(a,{y:-3,duration:.25})
 a.onpointerleave=()=>gsap.to(a,{y:0,duration:.3})
}
el('dialog').onclick=()=>el('dialog').close()
if(!light){
 for(const a of all('a[href^="/"]'))a.addEventListener('pointerenter',()=>{
 const id=a.pathname.split('/').pop()
 if(['architecture','lobby','explorer'].includes(id)||id.startsWith('office-'))import('/resources.js').then(m=>m.prefetch(['architecture','explorer'].includes(id)?'exterior':id))
 },{once:true})
}
if(el('#arrival')){
 if(light){const opening=el('#opening');opening?.classList.add('gone')}
 const detail=el('#live img')
 if(detail.dataset.src){
 const prepare=()=>{detail.src=detail.dataset.src;removeEventListener('scroll',prepare)}
 if(scrollY>0)prepare();else addEventListener('scroll',prepare,{passive:true})
 }
 import('/act.js')
}
if(el('#time'))el('#time').onclick=e=>{e.target.textContent=el('.time').classList.toggle('night')?'Show daylight':'Show dusk'}
if(el('#route'))el('#route').onclick=e=>{e.target.textContent=el('.access').classList.toggle('trace')?'Clear route':'Trace access'}
if(!reduce&&window.gsap){
 gsap.registerPlugin(ScrollTrigger)
 for(const img of all('.plate img,.street img,.materials img,.amen figure'))gsap.fromTo(img,{scale:1.12},{scale:1,scrollTrigger:{trigger:img.parentElement,start:'top bottom',end:'bottom top',scrub:true}})
 for(const h of all('.pad>h1,.pad>h2'))gsap.from(h,{y:26,clipPath:'inset(0 0 100%)',duration:.75,scrollTrigger:{trigger:h,start:'top 96%'}})
}
for(const roll of all('.roll')){
 const controls=document.createElement('div');controls.className='tabs';controls.innerHTML='<button aria-label="Previous workspace">←</button><button aria-label="Next workspace">→</button>'
 controls.onclick=e=>{if(e.target.tagName==='BUTTON')roll.scrollBy({left:(e.target===controls.firstChild?-1:1)*roll.firstChild.offsetWidth,behavior:reduce?'instant':'smooth'})};roll.after(controls)
}
let chosen=all('[data-compare]').slice(0,2).map(o=>o.dataset.compare)
for(const btn of all('[data-compare]'))btn.onclick=()=>{const id=btn.dataset.compare
 if(chosen.includes(id)){if(chosen.length>1)chosen=chosen.filter(x=>x!==id)}else chosen=[...chosen.slice(-1),id]
 for(const b of all('[data-compare]'))b.setAttribute('aria-pressed',chosen.includes(b.dataset.compare))
 for(const a of all('[data-unit]'))a.hidden=!chosen.includes(a.dataset.unit)
}
let api,rooms,frame=0,last=-1,active=null,walking=false,resync=()=>{}
async function load(host,id,mode){
 rooms=await import('/rooms.js');const result=await rooms.mount(host,id,mode)
 if(result){api=result;return result}
}
const approach=el('.approach')
if(approach&&!light){
 const stage=el('.streetLive'),inside=el('.runway')
 approach.classList.add('connected')
 let scene,near=true,progress=0
 const approachFrame=()=>{
 const rect=approach.getBoundingClientRect()
 progress=Math.min(1,Math.max(0,-rect.top/(rect.height-innerHeight)))
 const entry=Math.max(0,(progress-.78)/.22)
 inside.style.setProperty('--door',Math.min(1,entry))
 stage.style.opacity=String(Math.min(1,(1-progress)*11))
 if(progress>.26)import('/resources.js').then(m=>m.prefetch('lobby'))
 scene?.seek(progress,near)
 }
 new IntersectionObserver(([entry])=>{near=entry.isIntersecting;approachFrame()}).observe(approach)
 import('/exterior.js').then(m=>m.exterior(stage,true)).then(api=>{scene=api;approachFrame()}).catch(()=>stage.hidden=true)
 approachFrame();addEventListener('scroll',approachFrame,{passive:true});addEventListener('resize',approachFrame)
}
const run=el('.runway')
if(run&&!light){
 let busy=false,near=false
 const host=run.querySelector('.screen')
 host.addEventListener('failed',()=>host.style.opacity='0')
 el('[data-reset]').onclick=()=>api?.reset()
 host.addEventListener('paint',()=>sync())
 const sync=()=>{frame=0;if(walking)return;const r=run.getBoundingClientRect(),t=Math.min(1,Math.max(0,-r.top/(r.height-innerHeight)))
 host.style.opacity=host.classList.contains('on')?Math.min(1,t*7,(1-t)*8):0
 if(near&&!active&&!busy&&!api){busy=true;load(host,run.dataset.room,'walk').then(()=>{last=-1;sync()}).catch(()=>host.dataset.failed='true').finally(()=>busy=false)}
 if(api&&!active&&near&&last!==t){api.seek(t);last=t}
 }
 new IntersectionObserver(([e])=>{near=e.isIntersecting;sync()},{rootMargin:'200px'}).observe(run)
 resync=sync
 addEventListener('scroll',()=>{if(!frame)frame=requestAnimationFrame(sync)},{passive:true})
}
for(const b of all('[data-walk]'))b.onclick=async()=>{
 if(walking)return
 walking=true;b.disabled=true
 try{
  const walk=await import('/walk.js')
  rooms?.stop();api=null
  await walk.enter(b.dataset.walk,{title:b.dataset.title,design:b.dataset.design,opener:b,quality:light?'low':undefined,onClose:()=>{walking=false;b.disabled=false;last=-1;resync()}})
 }catch{walking=false;b.disabled=false}
}
for(const b of all('[data-scheme]'))b.onclick=()=>{const box=b.closest('.designs');for(const t of box.querySelectorAll('[data-scheme]'))t.setAttribute('aria-pressed',t===b);for(const f of box.querySelectorAll('[data-design-view]'))f.hidden=f.dataset.designView!==b.dataset.scheme}
if(location.hash==='#walk')el('[data-walk]')?.click()
function close(){
 if(!active)return
 rooms?.stop();api=null;active.host.remove();active.svg.hidden=false;active.svg.style.visibility='';active.b.textContent='Lift the plan into 3D';active=null
}
for(const b of all('[data-model]'))b.onclick=async()=>{
 if(active){close();return}
 const parent=b.closest('.sheet'),svg=parent.querySelector('svg'),host=document.createElement('div')
 host.className='stage3d';host.addEventListener('failed',()=>{if(active?.host===host)close()});parent.append(host);active={b,host,svg};b.textContent='Preparing plan…'
 host.addEventListener('unit',e=>{const n=e.detail.slice(-2);if(['typical-floor','ninth-floor'].includes(b.dataset.model)&&+n<=4&&!(b.dataset.model==='ninth-floor'&&n==='01'))location.href=parent.querySelector('[data-suite=office-'+n+']')?.getAttribute('href')||'/offices/office-'+n})
 try{let r=await load(host,b.dataset.model,'plan');if(!r||active?.host!==host)return;svg.style.visibility='hidden';b.textContent='Return to drawing';if(innerWidth<741)host.scrollIntoView({block:'center',behavior:reduce?'instant':'smooth'})}catch{close();b.textContent='3D unavailable · Retry'}
}
function show(id){close();for(const tab of all('[data-tab]'))tab.setAttribute('aria-pressed',tab.dataset.tab===id)
 for(const sheet of all('#plans .sheet')){sheet.hidden=sheet.dataset.floor!==id;sheet.classList.toggle('chosen',!sheet.hidden)}}
function context(value){
 for(const a of all('#plans [data-suite]'))a.setAttribute('href','/offices/'+a.dataset.suite+(value&&value!=='0'?'?level='+value:''))
}
for(const a of all('#plans [data-suite]')){
 const mark=on=>a.closest('.sheet').querySelectorAll('[data-suite="'+a.dataset.suite+'"]').forEach(link=>link.classList.toggle('lit',on))
 a.onfocus=a.onpointerenter=()=>mark(true)
 a.onblur=a.onpointerleave=()=>mark(false)
}
for(const b of all('[data-tab]')){
 b.dataset.level=({'ground-floor':'0','ninth-floor':'9'})[b.dataset.tab]||''
 b.onclick=()=>{show(b.dataset.tab);context(b.dataset.level)}
}
if(el('#plans'))show('typical-floor')
const building=el('.model')
if(building){
 const host=document.createElement('div');host.className='stage3d';building.append(host)
 let n=4,buildingApi
 function change(i,explicit=true){n=Math.max(0,Math.min(9,i));el('output').textContent=n?'0'+n:'G';buildingApi?.select(n)
 if(explicit){el('#openPlan').dataset.level=String(n);context(String(n))}
 show(!n?'ground-floor':n===9?'ninth-floor':'typical-floor')}
 const open=()=>load(host,'exterior','tower').then(r=>{buildingApi=r;r?.select(n)}).catch(()=>{})
 if(!light)open()
 host.addEventListener('level',e=>change(e.detail))
 for(const b of all('[data-step]'))b.onclick=()=>change(n+Number(b.dataset.step))
 el('#openPlan').onclick=()=>{context(el('#openPlan').dataset.level);show(!n?'ground-floor':n===9?'ninth-floor':'typical-floor')}
 new IntersectionObserver(([e])=>{if(e.isIntersecting&&!light&&buildingApi&&!host.querySelector('canvas')){close();open()}}).observe(building)
}
}
if(window.hydrated)boot();else window.addEventListener("readyV3",boot,{once:true})
