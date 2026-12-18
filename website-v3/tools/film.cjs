const {chromium}=require('playwright'),fs=require('fs'),{execFileSync}=require('child_process')
;(async()=>{const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
try{
for(const id of process.argv.slice(2)){
const p=await b.newPage({viewport:{width:1080,height:680}}),c=await p.context().newCDPSession(p),wait=n=>p.waitForTimeout(n)
p.on('pageerror',e=>console.log(e.message.slice(0,120)))
await p.goto('http://localhost:3074/'+id);await wait(1700)
const frames=[]
c.on('Page.screencastFrame',e=>{c.send('Page.screencastFrameAck',{sessionId:e.sessionId}).catch(()=>{});if(!frames.length||e.metadata.timestamp-frames.at(-1)[0]>.059)frames.push([e.metadata.timestamp,e.data])})
await c.send('Page.startScreencast',{format:'jpeg',quality:86})
await wait(500)
if(id==='explorer'){
for(const i of [1,1,-1]){await p.click('[data-step="'+i+'"]');await wait(960)}
await p.click('#openPlan');await wait(1100);await p.click('.chosen [data-model]');await wait(1800)
await p.mouse.move(400,360);await p.mouse.down();await p.mouse.move(240,360,{steps:22});await p.mouse.up()
}else{
await p.evaluate(()=>new Promise(done=>{
const r=document.querySelector('.runway'),end=r?r.offsetTop+r.offsetHeight-innerHeight*.55:document.querySelector('#detail').offsetTop,start=performance.now()
function frame(t){const dt=(t-start)/1000,u=Math.min(1,dt/7,(10-dt)/3+.45)
scrollTo({top:end*(.5-.5*Math.cos(Math.PI*u)),behavior:'instant'});if(dt<10)requestAnimationFrame(frame);else done()}
requestAnimationFrame(frame)}))}
await wait(550);await c.send('Page.stopScreencast');console.log(id,frames.length,await p.locator('[data-progress]').evaluateAll(a=>a.map(x=>x.dataset.progress)))
await p.close()
const list=frames.map(([t,data],i)=>{fs.writeFileSync('.tmp/movie'+i+'.jpg',Buffer.from(data,'base64'));return "file 'movie"+i+".jpg'\nduration "+Math.max(.001,(frames[i+1]?.[0]||t+.4)-t)})
fs.writeFileSync('.tmp/film.txt',list.join('\n'));execFileSync('ffmpeg',['-loglevel','error','-y','-f','concat','-i','.tmp/film.txt','-vf','fps=24','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-movflags','+faststart','review/'+id.split('/').pop()+'.mp4'])
}
}finally{await b.close()}})()
