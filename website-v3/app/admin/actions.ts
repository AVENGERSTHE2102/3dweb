'use server'
import {cookies,headers} from 'next/headers'
import {redirect} from 'next/navigation'
import {revalidatePath} from 'next/cache'
import {salesSession,salesData} from '../../lib/sales'
import {z} from 'zod'

async function requireOrigin(){
 const origin=(await headers()).get('origin')
 if(!process.env.SITE_URL||origin!==process.env.SITE_URL)throw Error('Invalid request')
}

export async function login(form:FormData){
 await requireOrigin()
 if(!process.env.SUPABASE_URL||!process.env.SUPABASE_SERVICE_ROLE_KEY)redirect('/admin?error=configuration')
 const email=z.email().parse(form.get('email')),password=z.string().min(8).max(128).parse(form.get('password'))
 const r=await fetch(process.env.SUPABASE_URL+'/auth/v1/token?grant_type=password',{method:'POST',headers:{apikey:process.env.SUPABASE_SERVICE_ROLE_KEY!,'Content-Type':'application/json'},body:JSON.stringify({email,password}),cache:'no-store'})
 if(!r.ok)redirect('/admin?error=credentials')
 const token=await r.json()
 ;(await cookies()).set('west_session',token.access_token,{httpOnly:true,secure:process.env.NODE_ENV==='production',sameSite:'strict',path:'/admin',maxAge:Math.min(token.expires_in,3600)})
 redirect('/admin')
}

export async function logout(){
 await requireOrigin()
 ;(await cookies()).delete({name:'west_session',path:'/admin'})
 redirect('/admin')
}

const stages=['New','Contacted','Qualified','Visit Requested','Visit Confirmed','Visit Completed','Negotiation','Won','Lost'] as const

export async function updateLead(form:FormData){
 await requireOrigin()
 const user=await salesSession();if(!user)throw Error('Unauthorized')
 const id=z.uuid().parse(form.get('id'))
 const leads=await salesData('leads','id=eq.'+id+'&select=id,assigned_to')
 if(!leads[0]||(user.role==='representative'&&leads[0].assigned_to!==user.id))throw Error('Forbidden')
 const stage=z.enum(stages).parse(form.get('stage'))
 const patch:Record<string,unknown>={stage}
 const assigneeRaw=String(form.get('assigned_to')||'')
 if(user.role!=='representative'&&form.has('assigned_to')){
  patch.assigned_to=assigneeRaw?z.uuid().parse(assigneeRaw):null
 }
 await salesData('leads','id=eq.'+id,'PATCH',patch)
 const note=z.string().trim().max(2000).parse(form.get('note')||'')
 if(note)await salesData('activities','','POST',{lead_id:id,user_id:user.id,note})
 const followUpRaw=String(form.get('follow_up_at')||'')
 if(followUpRaw){
  const due=z.iso.datetime({local:true}).or(z.iso.datetime()).parse(followUpRaw)
  await salesData('follow_ups','','POST',{id:crypto.randomUUID(),lead_id:id,user_id:user.id,due_at:new Date(due).toISOString()})
 }
 if(stage==='Visit Confirmed'){
  await salesData('site_visits','','POST',{id:crypto.randomUUID(),lead_id:id,confirmed_at:new Date().toISOString()})
 }
 await salesData('audit_logs','','POST',{user_id:user.id,action:'stage:'+stage,subject_id:id})
 revalidatePath('/admin')
}
