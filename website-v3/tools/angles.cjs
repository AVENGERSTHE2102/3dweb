const {chromium}=require('playwright'),sharp=require('sharp'),fs=require('fs')
;(async()=>{const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
try{let p=await b.newPage({viewport:{width:700,height:480}})
const frames=[]
const samples=[[.28,125],[.9,148],[1.4,175],[1.85,173],[2.1,172],[2.25,117],[2.58,82],[2.8,90],[2.5,-65],[2.2,-35],[2.37,-42],[2.7,-52]]
await p.route('**/shots.js',r=>r.fulfill({contentType:'text/javascript',body:fs.readFileSync('public/shots.js','utf8').replace(/'office-01':.*?,\r?\n/,"'office-01':"+JSON.stringify([[0,0],...samples,[3,0]].map(([t,y],i)=>[t,y,60,String(i)]))+",\n")}))
await p.goto('http://localhost:3074/offices/office-01')
for(let i=1;i<=samples.length;i++){
await p.evaluate(t=>{let r=document.querySelector('.runway');scrollTo({top:r.offsetTop+(r.offsetHeight-innerHeight)*t,behavior:'instant'})},i/13)
await p.waitForSelector('.screen.on');await p.waitForTimeout(360)
frames.push({input:await sharp(await p.screenshot()).resize(180,120).png().toBuffer(),left:180*((i-1)%4),top:120*Math.floor((i-1)/4)})}
await sharp({create:{width:720,height:360,channels:3,background:'black'}}).composite(frames).png().toFile('.tmp/angles.png')
}finally{await b.close()}})()
