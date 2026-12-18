export type EventName='visit'|'intro_completed'|'intro_skipped'|'hero_cta'|'enquiry_open'|'form_started'|'lead_success'|'lead_failed'|'visit_requested'|'brochure_requested'|'floor_explored'|'whatsapp_click'|'telephone_click'
export function track(event:EventName){window.dispatchEvent(new CustomEvent('west72:analytics',{detail:{event}}))}
export function attribution(){
 const url=new URL(location.href)
 const tags:Record<string,string>={}
 for(const field of ['source','medium','campaign','content','term']){
  const key='utm_'+field,v=url.searchParams.get(key)||''
  if(/^[\w .-]{1,80}$/.test(v)&&!/(?:\d[ .-]*){7}/.test(v))tags[key]=v
 }
 let referrer='';try{referrer=new URL(document.referrer).hostname.slice(0,180)}catch{}
 const landing=/^\/[a-zA-Z0-9/_-]*$/.test(location.pathname)?location.pathname.slice(0,120):'/'
 return {landing,referrer,...tags}
}