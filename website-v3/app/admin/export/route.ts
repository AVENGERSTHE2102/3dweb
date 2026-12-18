import {salesSession,salesData} from '../../../lib/sales'

const csvCell=(value:unknown)=>{
 const s=String(value??'')
 const safe=/^[=+\-@\t\r]/.test(s)?"'"+s:s
 return `"${safe.replace(/"/g,'""')}"`
}

export async function GET(){
 const user=await salesSession()
 if(!user)return new Response('Unauthorized',{status:401,headers:{'Cache-Control':'no-store'}})
 if(user.role==='representative')return new Response('Forbidden',{status:403,headers:{'Cache-Control':'no-store'}})
 const leads=await salesData('leads','select=id,name,mobile,email,stage,assigned_to,created_at&order=created_at.desc&limit=1000') as Array<Record<string,unknown>>
 const header=['id','name','mobile','email','stage','assigned_to','created_at']
 const lines=[header.join(','),...leads.map(row=>header.map(col=>csvCell(row[col])).join(','))]
 return new Response(lines.join('\r\n'),{
  status:200,
  headers:{
   'Content-Type':'text/csv; charset=utf-8',
   'Content-Disposition':'attachment; filename="72west-leads.csv"',
   'Cache-Control':'no-store'
  }
 })
}
