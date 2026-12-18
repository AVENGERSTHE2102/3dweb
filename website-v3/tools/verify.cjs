const {chromium}=require('playwright'),sharp=require('sharp'),fs=require('fs')
;(async()=>{const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
try{for(const w of [1440,390]){
const p=await b.newPage({viewport:{width:w,height:w===390?844:900},hasTouch:w===390,isMobile:w===390})
p.on('pageerror',e=>console.log('error',e.message.slice(0,180)));p.on('console',m=>{if(m.type()==='error')console.log('console',m.text().slice(0,130))})
p.setDefaultTimeout(6500);const wait=n=>p.waitForTimeout(n),snap=async n=>{const buf=await p.screenshot({path:'review/v3-'+n+w+'.jpg',quality:87});await sharp(buf).resize(w===390?180:380).png().toFile('.tmp/'+n+w+'.png')}
for(const id of (process.argv.slice(2).length?process.argv.slice(2):['','lobby','explorer','offices/office-03','workspaces','amenities','location','compare-offices','contact','architecture','floor-plans','developer','offices/office-01','offices/office-02','offices/office-04','offices/proposed-full-floor'])){
 const name=id.split('/').pop()||'home',res=await p.goto('http://localhost:3074/'+id);await wait(id?1000:5400)
 console.log(w,name,res.status(),await p.evaluate(()=>document.body.scrollWidth-innerWidth))
 await snap(name)
 if(id==='lobby'||id.startsWith('offices/')){
 await p.evaluate(()=>{const r=document.querySelector('.runway');scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*.46,behavior:'instant'})});await wait(1450);await snap(name+'Walk')
 console.log('motion',await p.locator('.screen').getAttribute('data-progress'))
 }
 if(id==='explorer'){await p.locator('[data-step="1"]').click();await wait(900);await snap('selected');await p.locator('#openPlan').click();await wait(1300);await snap('plan');await p.locator('.chosen [data-model]').click();await wait(1300);await snap('iso');console.log('plan',await p.locator('.chosen button').innerText())}
 if(id==='architecture'){await p.mouse.wheel(0,800);await wait(1800);await snap('live')}
}
await p.close()}}finally{await b.close()}})()
