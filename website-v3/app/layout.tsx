import '../design.css'
import '../act.css'
import './west.css'
import {publish,origin} from '../lib/book'
export const metadata={metadataBase:new URL(origin||'http://localhost:3074'),robots:{index:publish,follow:publish},verification:{google:process.env.SEARCH_CONSOLE,other:{'msvalidate.01':process.env.BING_VERIFICATION||''}},icons:{icon:'/assets/mark.svg'}}
export default function Layout({children}:{children:React.ReactNode}){return <html lang="en"><head><style dangerouslySetInnerHTML={{__html:`
#opening{position:fixed;inset:0;z-index:500;background:#121b23;color:white;display:grid;place-items:center;animation:escape 0s 6s forwards;transition:clip-path .75s cubic-bezier(.7,0,.18,1);clip-path:inset(0)}
#opening.gone{clip-path:inset(0 50%);pointer-events:none}
#opening img{position:absolute;width:130px;height:auto;object-fit:contain;animation:west .64s .85s both}
#opening img:first-child{background:#fff;aspect-ratio:1;padding:8px;border-radius:50%;animation:arav .94s both}
#opening button,#opening a{position:absolute;bottom:6vh;right:6vw;color:white;font-size:14px}
#opening a{left:6vw;right:auto}
@keyframes escape{to{visibility:hidden;pointer-events:none}}
@keyframes west{from{clip-path:inset(100% 0 0)}to{clip-path:inset(0)}}
@keyframes arav{0%{opacity:0}30%,70%{opacity:1}100%{opacity:0;transform:translateY(-12px)}}
@media(prefers-reduced-motion:reduce){#opening{display:none}}
`}}/><script dangerouslySetInnerHTML={{__html:"try{if(sessionStorage.getItem('seen')||location.hash)document.currentScript.previousElementSibling.sheet.insertRule('#opening{display:none!important}')}catch{}"}}/><script type="importmap" dangerouslySetInnerHTML={{__html:JSON.stringify({imports:{three:'/vendor/three.module.min.js'}})}}/></head><body>{children}</body></html>}
