import 'server-only'
import {cookies} from 'next/headers'
export type SalesUser={id:string,email:string,role:'administrator'|'manager'|'representative'}
export async function salesSession():Promise<SalesUser|null>{
 const token=(await cookies()).get('west_session')?.value,url=process.env.SUPABASE_URL,key=process.env.SUPABASE_SERVICE_ROLE_KEY
 if(!token||!url||!key)return null
 const r=await fetch(url+'/auth/v1/user',{headers:{apikey:key,Authorization:'Bearer '+token},cache:'no-store'})
 if(!r.ok)return null
 const user=await r.json()
 const roles=await fetch(url+'/rest/v1/sales_users?id=eq.'+encodeURIComponent(user.id)+'&active=eq.true&select=id,email,role',{headers:{apikey:key,Authorization:'Bearer '+key},cache:'no-store'})
 const rows=roles.ok?await roles.json():[]
 return rows[0]||null
}
export async function salesData(table:string,query:string,method='GET',body?:unknown){
 const key=process.env.SUPABASE_SERVICE_ROLE_KEY!
 const endpoint=process.env.SUPABASE_URL+'/rest/v1/'+table+(query?'?'+query:'')
 const r=await fetch(endpoint,{method,headers:{apikey:key,Authorization:'Bearer '+key,'Content-Type':'application/json',Prefer:'return=representation'},body:body?JSON.stringify(body):undefined,cache:'no-store'})
 if(!r.ok)throw Error('Sales data unavailable')
 return r.json()
}
