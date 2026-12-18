import {sample} from './shots.js'
import {read as asset} from './resources.js'
import * as T from 'three'
import {GLTFLoader} from './vendor/loaders/GLTFLoader.js'
let generation=0,release=()=>{}
export function stop(){generation++;release();release=()=>{}}
export async function mount(host,id,mode){
 stop()
 const token=generation,controller=new AbortController()
 release=()=>controller.abort()
 const read=ext=>asset(id,ext)
 const [data,tour]=await Promise.all([read('glb'),mode==='tower'?null:read('json')])
 const {scene:model}=await new GLTFLoader().parseAsync(data,'')
 const disposeModel=()=>model.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.map?.dispose();o.material.dispose()}})
 if(token!==generation){disposeModel();return}
 if(id==='lobby'){
 const tex=await new T.TextureLoader().loadAsync('/assets/enamel.webp')
 if(token!==generation){tex.dispose();disposeModel();return}
 tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4
 model.traverse(o=>{if(/^72[_ ]?West/i.test(o.name))o.userData.sign=true})
 const enamel=new T.Mesh(new T.PlaneGeometry(.826,1.077),new T.MeshStandardMaterial({map:tex,alphaTest:.39,roughness:.38,emissive:0xffffff,emissiveMap:tex,emissiveIntensity:.24}))
 enamel.position.set(.053,2.218,5.007);enamel.rotation.y=Math.PI/2;model.add(enamel)
 }
 const render=new T.WebGLRenderer({antialias:true,alpha:true}),scene=new T.Scene(),cam=new T.PerspectiveCamera(40,1,.04,300),canvas=render.domElement
 render.toneMapping=T.ACESFilmicToneMapping;render.toneMappingExposure=1.16
 host.append(canvas)
 const bg=new T.Color(mode==='tower'?'#dfe6e8':'#e9ece9')
 scene.background=bg
 const hemi=new T.HemisphereLight(0xfff9eb,0xb9aea4,1.25),sun=new T.DirectionalLight(0xffe2c7,2.2)
 sun.position.set(-12,18,15);scene.add(model,hemi,sun)
 const env=document.createElement('canvas');env.width=512;env.height=256
 const c=env.getContext('2d'),g=c.createLinearGradient(0,0,0,256)
 for(const [f,color] of [[0,'#d6ecff'],[.48,'#aebed2'],[.55,'#534741'],[1,'#b09782']])g.addColorStop(f,color)
 c.fillStyle=g;c.fillRect(0,0,512,256);c.fillStyle='#fff8e7';for(let x=0;x<512;x+=84)c.fillRect(x,58,32,65)
 const texture=new T.CanvasTexture(env);texture.mapping=T.EquirectangularReflectionMapping;texture.colorSpace=T.SRGBColorSpace;scene.environment=texture;scene.environmentIntensity=.72
 if(mode==='walk'){
 const haze=c.createLinearGradient(0,62,0,155)
 haze.addColorStop(0,'#8eb1d1');haze.addColorStop(.65,'#fff3dd');haze.addColorStop(1,'#b5bec2')
 c.fillStyle=haze;c.fillRect(0,50,512,117)
 for(let x=0;x<512;x+=9){
 const y=126+Math.round(Math.sin(x*.36)*5+Math.cos(x)*4)
 c.fillStyle=x%2?'#a1afb9':'#c2cbd1';c.fillRect(x,y,8,160-y)
 c.fillStyle='#d6dcdd';for(let yy=y+1;yy<160;yy+=2)c.fillRect(x,yy,7,.5)
 }
 texture.needsUpdate=true;scene.background=texture;scene.backgroundBlurriness=.04;scene.backgroundIntensity=1.48
 }
 const all=[],levels=[],tower=mode==='tower',plan=mode==='plan'
 model.traverse(o=>{
 if(!o.isMesh&&(/^Floor_\d{2}$/.test(o.name)||o.name.startsWith('Roof')))levels.push([o,o.position.y,Number(o.name.slice(-2))|| (o.name.startsWith('Roof')?10:0)])
 if(!o.isMesh)return
 const m=o.material
 if(tower)o.material=m.clone()
 if(/Glass|IGU/.test(m.name)){o.material.depthWrite=false;o.material.side=T.FrontSide;o.material.opacity=tower?.32:.12;o.material.roughness=.09;o.material.envMapIntensity=1.45}
 if(/Stone|Marble/.test(m.name))m.roughness=.29
 if(!tower&&m.name==='Screen'){m.roughness=.25;m.color.set('#273745')}
 if(!tower&&!plan&&/Stone|Marble|Ash|White|Oak|Linen/.test(m.name)){
 m.onBeforeCompile=s=>{s.vertexShader='varying vec3 sitePos;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nsitePos=(modelMatrix*vec4(transformed,1.)).xyz;')
 s.fragmentShader='varying vec3 sitePos;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
 float heightFade=smoothstep(0.,.75,sitePos.y);
 float pool=pow(.5+.5*cos(sitePos.z*3.1),4.)*smoothstep(1.,3.,sitePos.y);
 float strip=sin(sitePos.x*4.8+sitePos.z*1.4)*.5+.5;
 outgoingLight*=(.66+.28*heightFade)*(.94+.06*strip);
 outgoingLight+=diffuseColor.rgb*vec3(.3,.22,.12)*pool;
 #include <opaque_fragment>`)}
 }
 all.push(o)
 })
 const keys=tour?.keys||[],walk=keys.filter(k=>/Entrance|Reception|Workstations|Lift/.test(k.label)),focus=new T.Vector3(),rot=new T.Quaternion()
 if(mode==='walk'&&!plan){
 for(const k of walk.slice(1)){const lamp=new T.PointLight(0xffe7c9,8,5);lamp.position.fromArray(k.position);lamp.position.y=2.7;scene.add(lamp)}
 }
 let hover=-1,level=4,selected=-1,progress=0,azimuth=0,scale=1,pending=0,active=true,dead=false,last=0,dpr=Math.min(devicePixelRatio,innerWidth<740?1.25:1.45),slow=0
 const marker=document.createElement('button')
 marker.className='point';marker.hidden=true;marker.setAttribute('aria-label','Focus on the architectural detail')
 if(!plan&&!tower)host.append(marker)
 let marked=null
 marker.onclick=()=>{if(!marked)return
 const angle=Math.atan2(cam.position.x-marked.x,cam.position.z-marked.z)
 const yaw=sample(id,walk,progress).yaw
 const delta=Math.atan2(Math.sin(yaw-angle),Math.cos(yaw-angle))
 const dest=T.MathUtils.clamp(delta,-.62,.62)
 if(window.gsap)gsap.to(control,{value:dest,duration:.55,overwrite:true});else control.value=dest}
 const control={get value(){return azimuth},set value(v){azimuth=v;request()}}
 function draw(){
 pending=0;if(dead||document.hidden||!active)return
 const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return
 if(canvas.width!==Math.floor(w*dpr)||canvas.height!==Math.floor(h*dpr)){render.setPixelRatio(dpr);render.setSize(w,h,false)}
 cam.aspect=w/h
 if(tower){
 level+=(selected-level)*.15
 const pan=(level-4)*.38
 cam.fov=38;cam.position.set(-26+pan,30+pan,Math.max(82,53/cam.aspect));cam.lookAt(0,20+pan,-8)
 let again=false
 for(const [o,base,i] of levels){const y=base+(selected<0?0:i>selected?3:i<selected?-3:0)
 o.position.y+=(y-o.position.y)*.18;if(Math.abs(y-o.position.y)>.01)again=true
 if(o.userData.tint!==selected+hover*20){o.userData.tint=selected+hover*20;o.traverse(m=>{if(m.isMesh&&!/LED|Cove/.test(m.material.name))m.material.emissive.setHex(i===selected?0x04676a:i===hover?0x894720:0)})}}
 if(again)request()
 }else if(plan){
 const key=keys[1];focus.fromArray(key.target);cam.position.fromArray(key.position).sub(focus).multiplyScalar(Math.max(.84,.82/cam.aspect)*scale).applyAxisAngle(new T.Vector3(0,1,0),azimuth+.42*progress).add(focus);cam.lookAt(focus);cam.fov=key.verticalFOV
 }else{
 const shot=sample(id,walk,progress)
 cam.position.fromArray(shot.position)
 cam.rotation.set(id==='lobby'?.105*Math.sin(progress*Math.PI):-.115,shot.yaw-azimuth,0,'YXZ')
 cam.fov=shot.fov+(w<h?11:0)
 const label=host.parentElement.querySelector('[data-caption]')
 if(label&&label.textContent!==shot.caption)label.textContent=shot.caption
  }
 cam.updateProjectionMatrix();render.render(scene,cam)
 if(!plan&&!tower){
 const shot=sample(id,walk,progress)
 const look=new T.Vector3().fromArray({
 'office-01':[8.95,1.04,2.1],'office-02':[6.2,1.03,5.74],
 'office-03':progress<.59?[7.34,1,8.2]:[12,1.09,7.18],
 'office-04':progress<.35?[11.62,1,4.53]:[11.35,1.09,10.19],
 'proposed-full-floor':progress<.57?[25,1,16]:[22,1,7.7]
 }[id]||[0,0,0])
 marked=id==='lobby'?new T.Vector3(.06,2.21,5.01):look
 const pos=marked.clone().project(cam)
 marker.hidden=pos.z>=1||pos.z<=-1||Math.abs(pos.x)>.8||Math.abs(pos.y)>.52||Math.abs(azimuth)>.16
 marker.style.left=(50+pos.x*50)+'%';marker.style.top=(50-pos.y*50)+'%'
 marker.title=id==='lobby'?'72 West · Reception':shot.caption
 }
 if(!host.classList.contains('on')){host.classList.add('on');host.dispatchEvent(new Event('paint'))}host.dataset.progress=progress.toFixed(3);host.dataset.draws=render.info.render.calls
 const now=performance.now(),dt=now-last;last=now;if(dt>44&&dt<240&&++slow>5){dpr=Math.max(.8,dpr-.2);slow=0}
 }
 function request(){if(!pending&&!dead)pending=requestAnimationFrame(draw)}
 function select(n){selected=n;request()}
 function seek(p){progress=p;request()}
 function hit(e){
 const r=canvas.getBoundingClientRect(),ray=new T.Raycaster()
 ray.setFromCamera(new T.Vector2(2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height),cam)
 const obj=ray.intersectObjects(all.filter(m=>m.visible))[0]?.object
 if(e.type==='pointermove'){
 const n=levels.find(([group])=>group===obj?.parent)?.[2]??-1
 if(hover!==n){hover=n;canvas.style.cursor=n>=0?'pointer':'';request()}return
 }
 if(!obj)return
 if(tower){const level=levels.find(([group])=>group===obj.parent);if(level&&level[2]<10)host.dispatchEvent(new CustomEvent('level',{detail:level[2]}))}
 else if(plan&&obj.parent.name.startsWith('Office'))host.dispatchEvent(new CustomEvent('unit',{detail:obj.parent.name}))
 }
 if(tower){canvas.onpointermove=hit;canvas.onpointerleave=()=>{hover=-1;request()}}
 let dragged=false;canvas.onclick=e=>{if(!dragged)hit(e)}
 if(!tower){let start=null;canvas.style.touchAction='pan-y';canvas.onpointerdown=e=>{dragged=false;start=[e.clientX,azimuth];canvas.setPointerCapture(e.pointerId)};canvas.onpointermove=e=>{if(start){if(Math.abs(e.clientX-start[0])>5)dragged=true;azimuth=T.MathUtils.clamp(start[1]+(e.clientX-start[0])*.006,plan?-6:-.62,plan?6:.62);request()}};canvas.onpointerup=canvas.onpointercancel=()=>start=null}
 const resize=new ResizeObserver(request);resize.observe(host)
 const io=new IntersectionObserver(([e])=>{active=e.isIntersecting;if(active)request()});io.observe(host)
 document.addEventListener('visibilitychange',request)
 release=()=>{dead=true;marker.remove();window.gsap?.killTweensOf(control);cancelAnimationFrame(pending);resize.disconnect();io.disconnect();document.removeEventListener('visibilitychange',request);host.classList.remove('on');canvas.remove();texture.dispose();disposeModel();render.dispose()}
 canvas.onwebglcontextlost=()=>{if(token===generation){stop();host.dispatchEvent(new Event('failed'))}}
 for(const m of all)if(!tower)m.visible=!m.userData.sign&&!(plan?['Ceiling','Doors']:['Doors']).some(n=>m.name.includes(n))
 request()
 return {select,seek,reset(){if(window.gsap)gsap.to(control,{value:0,duration:.5,overwrite:true});else control.value=0}}
}
addEventListener('pagehide',e=>{if(!e.persisted)stop()})
