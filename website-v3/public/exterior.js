import {read} from './resources.js'
import * as T from 'three'
import {GLTFLoader} from './vendor/loaders/GLTFLoader.js'
export async function exterior(host,approach=false){
 host.dataset.state='loading'
 const {scene:model}=await new GLTFLoader().parseAsync(await read('exterior'),'')
 const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(40,1,.35,200)
 const env=document.createElement('canvas');env.width=1024;env.height=512
 const c=env.getContext('2d'),sky=c.createLinearGradient(0,0,0,512)
 for(const [stop,col] of [[0,'#314764'],[.39,'#8baad6'],[.49,'#f4c9a1'],[.51,'#475067'],[1,'#151c26']])sky.addColorStop(stop,col)
 c.fillStyle=sky;c.fillRect(0,0,1024,512)
 for(let x=0;x<1024;x+=24){const h=10+Math.sin(x*12)*9;c.fillStyle='#333845';c.fillRect(x,262-h,23,h+24);c.fillStyle='#f6d29a';for(let j=0;j<4;j++)c.fillRect(x+3+j*5,267-h,2,2)}
 const reflection=new T.CanvasTexture(env);reflection.colorSpace=T.SRGBColorSpace;reflection.mapping=T.EquirectangularReflectionMapping
 scene.environment=reflection;scene.background=new T.Color('#869fbd')
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12
 const sun=new T.DirectionalLight(0xffdbb4,2.1);sun.position.set(-22,30,16)
 scene.add(model,sun,new T.HemisphereLight(0xffeee0,0x887259,1.1))
 model.traverse(o=>{if(!o.isMesh)return
 const m=o.material
 if(m.name.startsWith('IGU')){m.depthWrite=false;m.side=T.FrontSide;m.opacity=.32;m.color.set('#667d95');m.metalness=.68;m.roughness=.105;m.envMapIntensity=1.45}
 if(m.name==='Pearl')m.emissiveIntensity=.82
 if(m.name==='LED'||m.name==='Cove')m.emissiveIntensity=3
 })
 if(approach){
 const plaza=new T.Mesh(new T.PlaneGeometry(110,80),new T.MeshStandardMaterial({color:0x756f68,roughness:.62}))
 plaza.rotation.x=-Math.PI/2;plaza.position.y=-.09;scene.add(plaza)
 const joints=new T.GridHelper(90,60,0x454542,0x514d48);joints.position.y=-.085;scene.add(joints)
 }
 const materials=new Set()
 model.traverse(o=>{if(!o.isMesh||materials.has(o.material))return
 const m=o.material;materials.add(m)
 if(!/Plaster|Porcelain|Linen|Oat|Fabric|Walnut|Weave|Cement|Leather/.test(m.name))return
 // Approximate indirect light falloff from ceiling fixtures and occlusion at slab edges.
 m.onBeforeCompile=shader=>{
 shader.vertexShader='varying vec3 roomPos;\n'+shader.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nroomPos=(modelMatrix*vec4(transformed,1.)).xyz;')
 shader.fragmentShader='varying vec3 roomPos;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
 float fy=(roomPos.y-6.2)/3.5;
 float localY=fract(fy);
 float cell=fract(sin(floor(fy)*17.4+floor((roomPos.x+14.)/6.)*31.)*721.4);
 float shade=smoothstep(.0,.23,localY)*(.35+.65*smoothstep(0.,.12,1.-localY));
 float pool=pow(.5+.5*cos(roomPos.x*1.5),3.)*smoothstep(.15,.91,localY);
 outgoingLight*=mix(vec3(.22,.23,.27),vec3(1.12,.74,.45),.2+.8*cell)*(.43+.68*shade);
 outgoingLight+=diffuseColor.rgb*vec3(1.,.52,.19)*pool*(.4+.8*cell);
 #include <opaque_fragment>`)
 }
 })
 let offset=0,drag=null
 const path=new T.CatmullRomCurve3([[-29,20,33],[-23,26,29],[-14,29,24],[-3,28,17],[6,19,22],[11,14,23]].map(v=>new T.Vector3(...v)))
 const target=new T.CatmullRomCurve3([[-8,25,0],[-11,34,0],[-10,35,0],[-6,29,0],[2,23,-1],[3,17,-2]].map(v=>new T.Vector3(...v)))
 const canvas=renderer.domElement;host.append(canvas)
 let pending=0,t=0,active=false,lost=false,w=0,h=0,last=0,slow=0,dpr=1
 function render(){
 pending=0;if(!active||lost||document.hidden)return
 const phone=host.clientWidth<740
 if(w!==host.clientWidth||h!==host.clientHeight){w=host.clientWidth;h=host.clientHeight;dpr=Math.min(devicePixelRatio,phone?1.35:1.2);renderer.setPixelRatio(dpr);renderer.setSize(w,h,false);cam.aspect=w/h}
 cam.position.copy(path.getPoint(t));cam.lookAt(target.getPoint(t));cam.fov=(phone?54:38)-6*Math.sin(t*Math.PI);cam.updateProjectionMatrix()
 if(approach){
 const ease=t*t*(3-2*t)
 cam.position.set(-5.4+5.3*ease,1.64,30-26.2*ease)
 cam.lookAt(0,2.1+10*(1-ease)**3,-.7)
 cam.fov=phone?66:48;cam.updateProjectionMatrix()
 } 
 if(!approach){
 const center=target.getPoint(t)
 cam.position.sub(center).applyAxisAngle(new T.Vector3(0,1,0),offset).add(center)
 cam.lookAt(center)
 }
 model.rotation.y=approach?0:.038*Math.sin(t*Math.PI)
 sun.intensity=1.25+1.1*t;scene.environmentIntensity=.87+.23*t
 renderer.render(scene,cam)
 const now=performance.now(),dt=now-last;last=now
 if(dt>42&&dt<350&&++slow>7&&dpr>.85){dpr=Math.max(.8,dpr-.2);renderer.setPixelRatio(dpr);slow=0}
 if(!host.classList.contains('ready')){host.classList.add('ready');host.dispatchEvent(new Event('frame'))}host.dataset.state='active';host.dataset.frame=t.toFixed(3);host.dataset.draws=renderer.info.render.calls
 }
 function seek(value,on){active=on;t=Math.min(1,value);if(!active){host.dataset.state='inactive';return}if(!pending)pending=requestAnimationFrame(render)}
 const resize=new ResizeObserver(()=>seek(t,active));resize.observe(host)
 function dispose(){if(lost)return;lost=true;cancelAnimationFrame(pending);resize.disconnect();host.classList.remove('ready');canvas.remove();reflection.dispose();model.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.map?.dispose();o.material.dispose()}});renderer.dispose()}
 canvas.addEventListener('webglcontextlost',dispose,{once:true})
 addEventListener('pagehide',e=>{if(!e.persisted)dispose()},{once:true})
 if(!approach){
 canvas.style.touchAction='pan-y'
 canvas.onpointerdown=e=>{drag=[e.clientX,offset];canvas.setPointerCapture(e.pointerId)}
 canvas.onpointermove=e=>{if(drag){offset=T.MathUtils.clamp(drag[1]+(e.clientX-drag[0])*.001,-.18,.18);seek(t,true)}}
 canvas.onpointerup=canvas.onpointercancel=()=>drag=null
 const reset=()=>{offset=0;seek(t,true)}
 canvas.ondblclick=reset
 const label=document.createElement('button')
 label.className='returnCam';label.textContent='Reset view ↺';host.append(label);canvas.addEventListener("webglcontextlost",()=>label.remove())
 label.onclick=reset
 document.querySelectorAll('.callout').forEach((a,i)=>{
 const hot=document.createElement('button')
 hot.textContent=i?'Face the glazing ↗':'Face the crown ↗'
 hot.onclick=()=>{const move={value:offset};gsap.to(move,{value:i?.16:-.16,duration:.85,onUpdate(){offset=move.value;seek(t,true)}})}
 a.append(hot)
 })
 }
 return {seek,dispose}
}
