const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
const base='http://localhost:3074'
try{
for(const variant of ['cold','touch','slow','failure','reduced']){
const touch=variant==='touch',p=await b.newPage({viewport:{width:touch?390:1360,height:touch?844:850},isMobile:touch,hasTouch:touch,reducedMotion:variant==='reduced'?'reduce':'no-preference'})
p.setDefaultTimeout(12500)
const c=await p.context().newCDPSession(p)
p.on('pageerror',e=>console.error('error',variant,e.message.slice(0,130)))
await p.addInitScript(()=>{window.measure={}
new PerformanceObserver(l=>{for(const e of l.getEntries())measure.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true})
new MutationObserver(()=>{const a=document.querySelector('#opening'),v=document.querySelector('#live');if(!a||!v)return
if(!measure.ready&&v.classList.contains('ready'))measure.ready=performance.now()
if(!measure.gone&&a.classList.contains('gone'))measure.gone=performance.now()
}).observe(document,{subtree:true,attributes:true,childList:true})})
if(variant==='failure')await p.addInitScript(()=>{const get=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(type,...args){return type.includes('webgl')?null:get.call(this,type,...args)}})
if(variant==='slow')await c.send('Network.emulateNetworkConditions',{offline:false,latency:180,downloadThroughput:350000,uploadThroughput:120000,connectionType:'cellular3g'})
const stats=()=>p.evaluate(()=>[measure,performance.getEntriesByType('resource').reduce((s,x)=>s+x.transferSize,0),performance.getEntriesByType('resource').filter(x=>x.name.endsWith('.glb')).map(x=>x.encodedBodySize),getComputedStyle(document.querySelector('#opening')).display])
await p.goto(base,{waitUntil:'domcontentloaded'})
console.log(variant,'first',await p.evaluate(()=>document.elementFromPoint(innerWidth/2,innerHeight/2)?.closest('#opening')?'shell':'content'))
if(touch){await p.touchscreen.tap(344,784);await p.waitForTimeout(1200);await p.tap('#menu');await p.tap('#directory a[href="/explorer"]');await p.waitForTimeout(2000)
await p.tap('[data-step="1"]');await p.tap('#openPlan');await p.waitForTimeout(800);await p.tap('.chosen .suiteIndex [data-suite="office-03"]');await p.waitForURL('**/office-03?level=5');await p.waitForTimeout(900);assert.equal(await p.inputValue('select'),'office-03')
await p.goBack();await p.waitForTimeout(600);console.log('back',p.url());await p.close();continue}
await p.waitForTimeout(5400);console.log(variant,JSON.stringify(await stats()))
if(variant==='cold'){
await p.reload();await p.waitForTimeout(2400);console.log('warm',JSON.stringify(await stats()))
for(const top of [1200,5500,1020,0]){
 await p.evaluate(t=>scrollTo({top:t,behavior:'instant'}),top);await p.waitForTimeout(580)
 console.log(top,await p.locator('#live').getAttribute('data-frame'))
}
await p.setViewportSize({width:768,height:1024});await p.mouse.wheel(0,990);await p.waitForTimeout(900)
console.log('resize',await p.locator('#live canvas').boundingBox())
}
if(variant==='failure'||variant==='reduced'){await p.click('.reserve');await p.waitForTimeout(900);assert(await p.locator('#visit form').isVisible())}
await p.close()
}
}finally{await b.close()}})()
