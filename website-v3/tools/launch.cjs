const {spawn}=require('node:child_process'),fs=require('fs')
const url='http://localhost:3074'
async function probe(){
 try{const r=await fetch(url,{signal:AbortSignal.timeout(2400)});return (await r.text()).includes('72 West by Arav Group')?'ok':'occupied'}catch{return 'offline'}
}
const open=()=>spawn('rundll32.exe',['url.dll,FileProtocolHandler',url],{stdio:'ignore'}).unref()
;(async()=>{
 const state=await probe()
 if(state==='ok')return open()
 if(state==='occupied')throw Error('Another application is on port 3074.')
 const mode=fs.existsSync('.next/BUILD_ID')?['start']:['dev','--webpack']
 const child=spawn(process.execPath,['node_modules/next/dist/bin/next',...mode,'-H','localhost','-p','3074'],{stdio:'inherit'})
 child.on('exit',code=>process.exit(code??1))
 for(let i=0;i<55;i++){await new Promise(r=>setTimeout(r,800));if(await probe()==='ok')return open()}
 console.error('Server startup timed out. Check the messages above.')
})()
