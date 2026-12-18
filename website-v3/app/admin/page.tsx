import {salesSession,salesData} from '../../lib/sales'
import {login,logout,updateLead} from './actions'
export const dynamic='force-dynamic'
export const metadata={robots:{index:false,follow:false}}

const stages=['New','Contacted','Qualified','Visit Requested','Visit Confirmed','Visit Completed','Negotiation','Won','Lost'] as const

type LeadRow={id:string,name:string,mobile:string,email:string|null,stage:string,assigned_to:string|null,created_at:string}
type SalesRow={id:string,email:string,role:string}
type AuditRow={id:number,action:string,subject_id:string|null,created_at:string}

export default async function Admin({searchParams}:{searchParams:Promise<{error?:string,stage?:string,q?:string}>}){
 const sp=await searchParams
 const user=await salesSession()
 if(!user){
  const err=sp.error==='configuration'?'Sales database credentials are not configured in this environment.':sp.error==='credentials'?'Invalid email or password.':''
  return <div className="adminPage"><main className="pageIntro"><h1>Sales access</h1><p>Access is restricted to authorized sales users.</p>{err&&<p className="problem" role="alert">{err}</p>}<form action={login}><label>Email<input type="email" name="email" required/></label><label>Password<input type="password" name="password" required minLength={8}/></label><button>Sign in</button></form></main></div>
 }
 const rawLeads=await salesData('leads','select=id,name,mobile,email,stage,assigned_to,created_at&order=created_at.desc&limit=200'+(user.role==='representative'?'&assigned_to=eq.'+user.id:'')) as LeadRow[]
 const team=user.role==='representative'?[]:await salesData('sales_users','active=eq.true&select=id,email,role&order=email.asc') as SalesRow[]
 const audits=user.role==='representative'?[]:await salesData('audit_logs','select=id,action,subject_id,created_at&order=created_at.desc&limit=15') as AuditRow[]

 const q=(sp.q||'').trim().toLowerCase()
 const stageFilter=sp.stage||''
 const leads=rawLeads.filter(l=>{
  if(stageFilter&&l.stage!==stageFilter)return false
  if(q&&![l.name,l.mobile,l.email||''].some(v=>v.toLowerCase().includes(q)))return false
  return true
 })

 return <div className="adminPage"><main className="pageIntro">
  <div className="adminTop">
   <div><p className="eyebrow">Signed in · {user.email} ({user.role})</p><h1>Sales enquiries</h1></div>
   <div className="adminActions">
    {user.role!=='representative'&&<a className="adminExport" href="/admin/export" download="72west-leads.csv">Export CSV</a>}
    <form action={logout}><button>Sign out</button></form>
   </div>
  </div>

  <form className="adminFilter" method="get" action="/admin">
   <label>Search<input type="search" name="q" defaultValue={sp.q||''} placeholder="Name, mobile or email"/></label>
   <label>Stage<select name="stage" defaultValue={stageFilter}><option value="">All stages</option>{stages.map(s=><option key={s}>{s}</option>)}</select></label>
   <button type="submit">Filter</button>
  </form>

  <p className="fineNote">Showing {leads.length} of {rawLeads.length} enquiries.</p>

  <div className="adminList">
   {leads.map(l=><article key={l.id} className="adminCard">
    <div className="adminCardHead"><h2>{l.name}</h2><span>{l.stage}</span></div>
    <p>{l.mobile}{l.email?` · ${l.email}`:''}</p>
    <form action={updateLead}>
     <input type="hidden" name="id" value={l.id}/>
     <label>Stage<select name="stage" defaultValue={l.stage}>{stages.map(s=><option key={s}>{s}</option>)}</select></label>
     {user.role!=='representative'&&<label>Assigned to<select name="assigned_to" defaultValue={l.assigned_to||''}><option value="">Unassigned</option>{team.map(t=><option key={t.id} value={t.id}>{t.email} ({t.role})</option>)}</select></label>}
     <label>Follow-up reminder (optional)<input type="datetime-local" name="follow_up_at"/></label>
     <label>Activity note<textarea name="note" maxLength={2000}/></label>
     <button>Save update</button>
    </form>
   </article>)}
  </div>

  {audits.length>0&&<section className="adminAudit"><h2>Recent audit log</h2><ul>{audits.map(a=><li key={a.id}>{a.created_at} — {a.action} ({a.subject_id||'system'})</li>)}</ul></section>}
 </main></div>
}
