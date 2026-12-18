const {chromium}=require('playwright'),sharp=require('sharp'),assert=require('node:assert/strict'),fs=require('fs')
;(async()=>{
const baseline=process.argv.includes('--baseline'),dir='../.recovery/act1/'
fs.mkdirSync(dir,{recursive:true})
const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
try{
for(const width of [1440,390]){
const p=await b.newPage({viewport:{width,height:width===390?844:900},isMobile:width===390,hasTouch:width===390})
p.on('pageerror',err=>console.log(err.message.slice(0,90)))
await p.addInitScript(()=>sessionStorage.setItem('seen','1'))
await p.goto('http://localhost:3074/')
await p.waitForTimeout(1400)
for(const [name,t] of [['hero',0],['facade',.52],['grid',1],['return',0]]){
await p.evaluate(t=>scrollTo({top:document.querySelector('#detail').offsetTop*t,behavior:'instant'}),t)
if(t===.52)await p.waitForSelector('#live.ready',{state:'attached',timeout:15000})
await p.waitForTimeout(1400)
const img=await p.screenshot(),path=dir+width+name+'.png'
if(baseline){assert(!fs.existsSync(path));fs.writeFileSync(path,img)}else{
const raw=x=>sharp(x).removeAlpha().raw().toBuffer(),a=await raw(path),c=await raw(img)
const delta=c.reduce((n,v,i)=>n+Math.abs(a[i]-v),0)/a.length
console.log(width,name,delta.toFixed(4));if(delta>2)process.exitCode=1
}
}
await p.close()}
}finally{await b.close()}})()
