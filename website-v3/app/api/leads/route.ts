import {persist,rateLimit} from '../../../lib/postgres'
import {schema} from '../../../lib/schema'
import {allowed,save} from '../../../lib/storage'
export const runtime='nodejs'
const reply=(status:number)=>Response.json({ok:status===201},{status,headers:{'Cache-Control':'no-store'}})
export async function POST(request:Request){
 const origin=request.headers.get('origin')||''
 const allowedOrigin=process.env.SITE_URL||'http://localhost:3074'
 if(origin!==allowedOrigin||request.headers.get('host')!==new URL(allowedOrigin).host)return reply(403)
 if(request.headers.get('content-type')?.split(';')[0]!=='application/json')return reply(415)
 if(Number(request.headers.get('content-length'))>4096||!request.body)return reply(413)
 try{
 const client=process.env.TRUST_PROXY==='yes'?request.headers.get('x-real-ip')||'unknown':'local'
 if(!(process.env.SUPABASE_URL?await rateLimit(client):allowed(client)))return reply(429)
 const reader=request.body.getReader();let size=0;const chunks=[]
 while(true){const {value,done}=await reader.read();if(done)break;size+=value.byteLength;if(size>4096){await reader.cancel();return reply(413)}chunks.push(value)}
 let data;try{data=JSON.parse(Buffer.concat(chunks).toString('utf8'))}catch{return reply(400)}
 const validation=schema.safeParse(data)
 if(!validation.success)return reply(422)
 return reply((process.env.SUPABASE_URL?await persist(validation.data):save(validation.data))?201:409)
 }catch{return reply(503)}
}
