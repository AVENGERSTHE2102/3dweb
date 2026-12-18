import {offices} from './book'
const groups=[
 ['Explore',['architecture','Architecture'],['lobby','Arrival & lobby'],['explorer','Building explorer'],['floor-plans','Floor plans'],['gallery','Gallery']],
 ['Workspaces',['workspaces','All spaces'],['compare-offices','Compare layouts'],...offices.map(([id,a])=>['offices/'+id,a+' sq. ft.'+(id.startsWith('proposed')?' · proposed':'')])],
 ['Project',['amenities','Amenities'],['location','Location'],['developer','Arav Group'],['insights','Planning a workspace'],['faq','Common questions']],
 ['Contact',['site-visit','Schedule a visit'],['contact','Sales enquiries']]
] as [string,...string[][]][]
export function Rail({page}:{page:string}){return <>
<header className={'spine '+(['','architecture','lobby'].includes(page)?'over':'paper')}>
<a href="/" aria-label="72 West home"><img src="/assets/mark.svg" alt="72 West"/></a>
<nav>{[['architecture','Architecture'],['lobby','Arrival'],['workspaces','Workspaces'],['explorer','Explore floors']].map(([n,t])=><a key={n} aria-current={n===page?'page':undefined} href={'/'+n}>{t}</a>)}</nav>
<a href="#visit" className="reserve" data-interest={page.startsWith('offices/')?page.slice(8):undefined}>Schedule a visit <span>↗</span></a>
<button id="menu" aria-label="Open menu" aria-haspopup="dialog"><i/><i/></button>
</header>
<dialog id="directory" aria-label="Property navigation"><button aria-label="Close menu">Close　×</button>
<div><img src="/assets/arrival.webp" alt="72 West architectural study"/><div>{groups.map(([heading,...links])=><section key={heading}><small>{heading}</small>{links.slice(0,heading==='Workspaces'?2:5).map(([n,t])=><a key={n} href={'/'+n}>{t}</a>)}</section>)}<a href="/">72 West　/　Home</a></div></div></dialog>
</>}
export function Closing(){return <footer className="closing">
<div className="signoff"><a href="/"><img src="/assets/mark.svg" alt="72 West"/></a><a href="/developer"><img src="/assets/arav-logo.svg" alt="Arav Group"/></a><a href="#visit">Schedule a visit ↗</a></div>
<div className="columns">{groups.map(([label,...links])=><div key={label}><small>{label}</small>{links.map(([n,t])=><a key={n} href={'/'+n}>{t}</a>)}{label==='Contact'&&<p>Ghatkopar West<br/>Mumbai, India</p>}</div>)}</div>
<div className="credits"><p>Architectural visualisations and proposed fit-outs are illustrative. Confirm plans and specifications with the developer.</p><a href="/disclosures">Disclosures</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a><small>Website by Mindlooms</small></div></footer>}
