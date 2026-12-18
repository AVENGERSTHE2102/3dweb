import {prepare} from './resources.js'
const $=s=>document.querySelector(s),hero=$('.tower'),sky=document.createElement('canvas')
$('.horizon').append(sky)
hero.decode().then(()=>{const c=sky.getContext('2d');sky.width=900;sky.height=600
c.drawImage(hero,0,0,hero.naturalWidth*.11,1,0,0,900,73)
c.drawImage(hero,0,0,hero.naturalWidth*.11,hero.naturalHeight,0,72,900,528)}).catch(()=>{})



const reduced=matchMedia('(prefers-reduced-motion:reduce)')
if(!reduced.matches&&window.gsap){
gsap.registerPlugin(ScrollTrigger)
prepare()
let engine,p=0,intersect=true,starting=false
const stage=$('#live')
const blinds=document.createElement('div')
blinds.className='blinds';blinds.innerHTML='<i></i>'.repeat(7);stage.after(blinds)
function update(){
 const active=intersect&&!document.hidden
 const shutter=Math.max(0,1-Math.abs(p-.185)/.08)
 stage.inert=p<.185;stage.style.visibility=p>=.185?'visible':'hidden'
 document.querySelectorAll('.callout').forEach((c,i)=>{c.inert=!(i?p>.70&&p<.96:p>.31&&p<.56)})
 blinds.style.setProperty('--extent',Math.min(1,shutter*1.55))
 if(p>.13&&!stage.querySelector('img').src)stage.querySelector('img').src=stage.querySelector('img').dataset.src
 if(active&&!starting&&!navigator.connection?.effectiveType?.includes('2g')&&!navigator.connection?.saveData&&(navigator.deviceMemory||8)>2){
 starting=true
 import('./exterior.js').then(m=>m.exterior(stage)).then(api=>{engine=api;update()}).catch(()=>stage.dataset.state='fallback')
 }
 engine?.seek(Math.max(0,(p-.12)/.88),active)
}
update()
new IntersectionObserver(([entry])=>{intersect=entry.isIntersecting;update()}).observe($('#arrival'))
document.addEventListener('visibilitychange',update)
const tl=gsap.timeline({defaults:{ease:'none'},scrollTrigger:{trigger:'#discover',start:'top top',end:'bottom bottom',scrub:.28},onUpdate(){p=this.progress();update()}})
tl.to('.meter b',{scaleX:1,duration:1},0).to('.title',{opacity:0,y:-64,duration:.17},0).to('.tower',{scale:1.08,duration:.28},0)

.to('#live img',{scale:1.2,xPercent:-5,duration:.8},.2)
const captions=document.querySelectorAll('.callout')
for(let i=0;i<2;i++){const at=.28+i*.39;tl.fromTo(captions[i],{opacity:0,y:25},{opacity:1,y:0,duration:.09},at).to(captions[i],{opacity:0,y:-20,duration:.08},at+.245)}
gsap.fromTo('.grid figure div',{clipPath:'inset(100% 0 0)'},{clipPath:'inset(0% 0 0)',stagger:.12,scrollTrigger:{trigger:'.grid',start:'top 75%',end:'top 20%',scrub:true}})
gsap.to('.grid img',{yPercent:-12,scrollTrigger:{trigger:'.grid',start:'top bottom',end:'bottom top',scrub:true}})
}
