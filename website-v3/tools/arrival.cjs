const {chromium}=require('playwright')
;(async()=>{const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
try{
 const p=await b.newPage({viewport:{width:1440,height:900}})
 p.on('pageerror',e=>console.log('error',e.message.slice(0,100)))
 await p.addInitScript(()=>{window.vitals={cls:0};new PerformanceObserver(l=>l.getEntries().forEach(e=>window.vitals.lcp=e.startTime)).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)vitals.cls+=e.value})).observe({type:'layout-shift',buffered:true})})
 for(const i of [0,1]){
 await p.goto('http://localhost:3074');await p.waitForTimeout(2050)
 console.log(await p.evaluate(()=>{const rs=['navigation','resource'].flatMap(type=>performance.getEntriesByType(type));return [vitals,rs.reduce((s,e)=>s+e.transferSize,0),rs.filter(e=>e.name.endsWith('glb')).length,document.body.scrollWidth-innerWidth]}))}
 await p.screenshot({path:'review/v3-home1440.jpg'})
 await p.mouse.wheel(0,1150);await p.waitForSelector('#live.ready',{state:'attached',timeout:10000});await p.waitForTimeout(650)
 console.log('Exterior live',await p.locator('#live canvas').count())
}finally{await b.close()}})()
