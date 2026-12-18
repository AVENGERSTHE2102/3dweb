const {chromium}=require('playwright'),sharp=require('sharp')
;(async()=>{const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
try{for(const w of [1200,390]){
 const mobile=w===390,p=await b.newPage({viewport:{width:w,height:mobile?844:750},isMobile:mobile,hasTouch:mobile})
 p.setDefaultTimeout(9000)
 p.on('pageerror',e=>console.log('ERROR',e.message.slice(0,130)))
 p.on('response',r=>{if(r.status()>=400)console.log(r.status(),r.url())})
 const wait=t=>p.waitForTimeout(t)
 async function snap(n){const buf=await p.screenshot({quality:83,path:'review/'+n+w+'.jpg'});await sharp(buf).resize(mobile?152:300).png().toFile('.tmp/'+n+w+'.png')}
 for(const id of process.argv.slice(2)){
 const k=id.split('/').pop()
 await p.goto('http://localhost:3074/'+(id==='start'?'':id),{waitUntil:'domcontentloaded'})
 if(id==='start'){
 await snap('loader');await wait(5100);await snap('start')
 console.log(w,'intro',await p.evaluate(()=>[document.querySelector('#opening').className,document.querySelector('#live').dataset.state,performance.getEntriesByType('resource').reduce((a,r)=>a+r.transferSize,0)]))
 await p.click('#menu');await wait(620);await snap('menu');await p.keyboard.press('Escape')
 for(const f of [.13,.185,.26,.65,.17,0]){
 await p.evaluate(f=>scrollTo({top:(document.querySelector('#discover').offsetHeight-innerHeight)*f,behavior:'instant'}),f);await wait(620);await snap('transition'+Math.round(f*1000))}
 await p.evaluate(()=>scrollTo({top:document.body.scrollHeight,behavior:'instant'}));await wait(800);await snap('closing');continue}
 await wait(850)
 for(const sel of (id==='lobby'?['.approach','.runway']:['.runway'])){
 for(const t of (mobile?[.28,.62]:[.14,.35,.53,.74,.88])){
 await p.evaluate(([sel,t])=>{const el=document.querySelector(sel);scrollTo({top:el.offsetTop+(el.offsetHeight-innerHeight)*t,behavior:'instant'})},[sel,t])
 await wait(t<.3?1350:460);if(sel==='.runway'&&t<.3)await p.waitForSelector('.screen.on');await snap((sel==='.approach'?'street':k)+Math.round(t*100))}
 console.log(w,sel,k,await p.evaluate(()=>[document.body.scrollWidth-innerWidth,document.querySelector('.screen')?.dataset.progress,document.querySelector('[data-caption]')?.innerText]))}
 }
 await p.close()
}}finally{await b.close()}})()
