const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{
const base='http://localhost:3074',b=await chromium.launch({channel:'msedge'})
try{
const p=await b.newPage({reducedMotion:'reduce'})
await p.addInitScript(()=>{window.metrics={cls:0};new PerformanceObserver(l=>l.getEntries().forEach(e=>window.metrics.lcp=e.startTime)).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)metrics.cls+=e.value})).observe({type:'layout-shift',buffered:true})})
for(const w of [1440,1440,360,430,768,1024,1920]){
await p.setViewportSize({width:w,height:900});await p.goto(base);await p.waitForTimeout(1300)
console.log(w,await p.evaluate(()=>{const rs=['navigation','resource'].flatMap(type=>performance.getEntriesByType(type));return [JSON.stringify(metrics),rs.reduce((s,e)=>s+e.transferSize,0),rs.filter(e=>e.name.endsWith('glb')).length,document.body.scrollWidth-innerWidth]}))}
await p.goto(base+'/explorer');await p.waitForTimeout(800);await p.click('[data-tab="ninth-floor"]');await p.click('.chosen svg a[data-suite=office-03]');await p.waitForURL('**/office-03?level=9');await p.waitForTimeout(700);await p.click('[data-interest]');assert.equal(await p.inputValue('select'),'office-03')
assert.equal(await p.getByText('Level 9 ×').count(),1);console.log('context ok')
const data={name:'Synthetic Test',mobile:'+12025550123',consent:true,office:'office-03',floor:'9',requestId:crypto.randomUUID(),interest:'Site visit',source:'visit',website:'',attribution:{landing:'/explorer',referrer:''}}
const post=async(d,origin=base)=>(await fetch(base+'/api/leads',{method:'POST',headers:{origin,'Content-Type':'application/json'},body:JSON.stringify(d)})).status
console.log('validation origin store retry export',await post({}),await post(data,'https://example.invalid'),await post(data),await post(data),(await fetch(base+'/admin/export',{redirect:'manual'})).status)
const db=new(require('node:sqlite').DatabaseSync)('.tmp/leads.sqlite',{readOnly:true});console.log('matching rows',db.prepare("select count(*) as n from leads where payload like ?").get('%'+data.requestId+'%'));db.close()
}finally{await b.close()}})()
