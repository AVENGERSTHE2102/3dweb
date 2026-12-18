// Explicit local administration only. No public HTTP endpoint or automatic network access.
import {DatabaseSync} from 'node:sqlite'
import {writeFileSync} from 'node:fs'
import path from 'node:path'
const volume=path.resolve(process.env.LEAD_VOLUME||'.data')
const db=new DatabaseSync(path.join(volume,'leads.sqlite'),{readOnly:process.argv[2]!=='deliver'})
const mode=process.argv[2]
if(mode==='export'){
 const rows=db.prepare('SELECT id,created,payload FROM leads ORDER BY created').all().map(({payload,...r})=>({...r,...JSON.parse(payload)}))
 writeFileSync(path.join(volume,'private-'+Date.now()+'.json'),JSON.stringify(rows,null,2),{mode:0o600,flag:'wx'})
 console.log('Exported to the private volume.')
}else if(mode==='deliver'){
 const url=new URL(process.env.DELIVERY_ENDPOINT)
 if(!process.env.DELIVERY_TOKEN||url.protocol!=='https:'||url.username||url.password)throw Error('Configure an authenticated HTTPS receiver.')
 for(const {id,created,payload} of db.prepare('SELECT id,created,payload FROM leads WHERE delivered=0 ORDER BY created LIMIT 50').all()){
  const r=await fetch(url,{method:'POST',redirect:'error',signal:AbortSignal.timeout(8000),headers:{'authorization':'Bearer '+process.env.DELIVERY_TOKEN,'content-type':'application/json','idempotency-key':id},body:JSON.stringify({id,created,lead:JSON.parse(payload)})})
  if(!r.ok)throw Error('Delivery failed. Entry retained for retry.')
  db.prepare('UPDATE leads SET delivered=1 WHERE id=?').run(id)
 }
}else throw Error('Use export or deliver.')
db.close()