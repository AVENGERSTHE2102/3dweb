'use client'
import {useState,useRef,useEffect} from 'react'
import {attribution,track} from './analytics'
import {offices} from './book'
export function Visit(){
 const [status,set]=useState(''),[office,select]=useState(''),[floor,level]=useState(''),key=useRef({data:'',id:''})
 useEffect(()=>{
 const requested=new URLSearchParams(location.search).get('level')
 const match=location.pathname.match(/^\/offices\/(office-0[1-4])$/)
 if(match&&requested&&/^[1-9]$/.test(requested)&&!(match[1]==='office-01'&&requested==='9')){
   queueMicrotask(()=>{level(requested);select(match[1])})
 }else{const here=location.pathname.match(/^\/offices\/([\w-]+)$/)?.[1];if(here&&offices.some(([id])=>id===here))queueMicrotask(()=>select(here))}
 Object.assign(window,{hydrated:true});window.dispatchEvent(new Event('readyV3'));const handler=(e:MouseEvent)=>{const el=(e.target as HTMLElement).closest<HTMLElement>('[data-interest],[data-level]');if(el?.dataset.interest)select(el.dataset.interest);if(el?.hasAttribute('data-level'))level(el.dataset.level||'')}
 document.addEventListener('click',handler);return()=>document.removeEventListener('click',handler)},[])
 return <section id="visit"><figure><img loading="lazy" src="/assets/entrance.webp" alt="Illustrated 72 West entrance"/></figure><div className="form"><div className="label">Private viewing</div><h2>Your next<br/>business address.</h2>
 <form method="post" action="/api/leads" onSubmit={async e=>{e.preventDefault();if(status==='Sending…')return
 const f=new FormData(e.currentTarget)
 const data={name:f.get('name'),mobile:f.get('mobile'),email:f.get('email'),website:f.get('website'),office,floor,interest:'Site visit',source:'visit',consent:f.has('consent'),attribution:attribution()}
 const raw=JSON.stringify(data);if(key.current.data!==raw)key.current={data:raw,id:crypto.randomUUID()}
 track('visit_requested');set('Sending…');try{const r=await fetch('/api/leads',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...data,requestId:key.current.id}),signal:AbortSignal.timeout(13000)})
 const stored=r.status===201&&(await r.json()).ok
 if(stored)track('lead_success')
 set(stored?'Request recorded. Your visit awaits confirmation.':r.status===422?'Check your full name, email and mobile number.':'Unable to confirm receipt. Please try again later.')}catch{set('Unable to confirm receipt. Please try again later.')}}}>
 <label>Full name<input required name="name" autoComplete="name" minLength={2} maxLength={90}/></label><label>Mobile number<input required type="tel" name="mobile" autoComplete="tel"/></label><label>Email · optional<input type="email" name="email" autoComplete="email"/></label>
 <input name="website" hidden tabIndex={-1} autoComplete="off" aria-hidden="true" style={{display:'none'}}/><label>Office preference<select value={office} onChange={e=>{select(e.target.value);level('')}}><option value="">No preference</option>{offices.map(([id,a])=><option key={id} value={id}>{a} sq. ft. {id.includes('proposed')?'proposed':''}</option>)}</select></label>
 {floor&&<button type="button" onClick={()=>level('')}>Level {floor} ×</button>}
 <label className="consent"><input type="checkbox" name="consent" required/>I agree to be contacted about this visit.</label><button disabled={status==='Sending…'} className="cta">Request a site visit</button><p className="assure">Your details are used only to arrange this visit. <a href="/privacy">Privacy</a></p><p role="status">{status}</p></form></div></section>
}
