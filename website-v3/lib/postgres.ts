import 'server-only'
import {createHash} from 'node:crypto'
import type {Lead} from './schema'
async function rpc(name:string,args:Record<string,unknown>){
 const url=process.env.SUPABASE_URL,key=process.env.SUPABASE_SERVICE_ROLE_KEY
 if(!url||!key)throw Error('Database unavailable')
 const response=await fetch(url+'/rest/v1/rpc/'+name,{method:'POST',headers:{apikey:key,Authorization:'Bearer '+key,'Content-Type':'application/json'},body:JSON.stringify(args),cache:'no-store',signal:AbortSignal.timeout(8000)})
 if(!response.ok)throw Error('Database unavailable')
 return response.json()
}
export async function persist(lead:Lead){return rpc('store_enquiry',{payload:lead,payload_digest:createHash('sha256').update(JSON.stringify(lead)).digest('hex')})}
export async function rateLimit(client:string){return rpc('allow_enquiry',{key_hash:createHash('sha256').update(Math.floor(Date.now()/600000)+client).digest('hex')})}
