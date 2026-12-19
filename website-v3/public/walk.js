// First-person walkthrough of an interior GLB.
// Owns one WebGL context for the lifetime of the overlay and releases everything on exit.
import * as T from 'three'
import {GLTFLoader} from './vendor/loaders/GLTFLoader.js'
import {RoomEnvironment} from './vendor/environments/RoomEnvironment.js'
import {EffectComposer} from './vendor/postprocessing/EffectComposer.js'
import {RenderPass} from './vendor/postprocessing/RenderPass.js'
import {GTAOPass} from './vendor/postprocessing/GTAOPass.js'
import {UnrealBloomPass} from './vendor/postprocessing/UnrealBloomPass.js'
import {OutputPass} from './vendor/postprocessing/OutputPass.js'
import {read} from './resources.js'

const EYE=1.47,RADIUS=.18,TIGHT=.13,CELL=.05,WALK=1.45,HURRY=2.9,ROUTE=1.7
const MOODS={
 day:{label:'Day',sun:4,sunColor:'#fff3e2',elev:30,turn:0,hemi:.6,sky:'#dfe9f7',ground:'#b5a38c',env:.6,led:.7,lamp:3.2,exposure:.92,bloom:.06},
 golden:{label:'Golden hour',sun:6.5,sunColor:'#ff8f45',elev:8,turn:.55,hemi:.2,sky:'#f4b98c',ground:'#4f3a30',env:.28,led:1.1,lamp:3.6,exposure:.95,bloom:.12},
 night:{label:'Night',sun:0,sunColor:'#9fb3d9',elev:40,turn:0,hemi:.035,sky:'#2b3854',ground:'#0f0d0c',env:.07,led:1.8,lamp:6,exposure:1,bloom:.2}
}
let session=null
export function active(){return !!session}
export function exit(){session?.close()}

export const DESIGNS={atelier:'Atelier',club:'Club',commons:'Commons'}
const DESIGNED=['office-01','office-02','office-03','office-04','proposed-full-floor']
export function designsFor(id){return DESIGNED.includes(id)?Object.keys(DESIGNS):[]}

export async function enter(id,options={}){
 const {title='',opener=null,quality,onClose,start:resume=null}=options
 const design=designsFor(id).includes(options.design)?options.design:designsFor(id)[0]||null
 if(session)return session.api
 const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches
 const touch=matchMedia('(pointer:coarse)').matches
 const tier=quality||new URLSearchParams(location.search).get('quality')||(touch||navigator.connection?.saveData||(navigator.hardwareConcurrency||8)<4||navigator.deviceMemory<=4?'low':'high')
 const ui=overlay(title,touch,design)
 document.body.append(ui.root)
 const scrollLock=document.documentElement.style.overflow
 document.documentElement.style.overflow='hidden'
 if(location.hash!=='#walk'&&!resume)history.pushState({walk:id},'',location.pathname+location.search+'#walk')
 ui.close.focus({preventScroll:true})

 let dead=false,frame=0
 const cleanup=[]
 const on=(target,type,fn,opts)=>{target.addEventListener(type,fn,opts);cleanup.push(()=>target.removeEventListener(type,fn,opts))}
 function close(swap){
  if(dead)return
  dead=true;session=null
  cancelAnimationFrame(frame)
  if(document.pointerLockElement)document.exitPointerLock()
  for(const fn of cleanup.splice(0))try{fn()}catch{}
  ui.root.remove()
  document.documentElement.style.overflow=scrollLock
  if(swap)return
  if(location.hash==='#walk')history.replaceState(history.state,'',location.pathname+location.search)
  opener?.focus({preventScroll:true})
  onClose?.()
 }
 let me=null
 function swap(next){
  if(next===design||dead)return
  const at=me&&{x:me.x,z:me.z,yaw:me.yaw,pitch:me.pitch,mood:ui.root.dataset.mood}
  close(true)
  enter(id,{...options,design:next,start:at||{}})
 }
 session={close,api:{close}}
 on(ui.close,'click',()=>close())
 ui.designs(designsFor(id),design,swap)
 const book=ui.root.querySelector('.walkBook'),form=document.getElementById('visit')
 if(form&&id!=='lobby'){book.hidden=false;book.dataset.interest=id
  on(book,'click',()=>{close();requestAnimationFrame(()=>{form.scrollIntoView({behavior:reduce?'auto':'smooth'});setTimeout(()=>form.querySelector('input:not([hidden])')?.focus({preventScroll:true}),reduce?0:700)})})}
 on(window,'popstate',()=>close())

 try{
  ui.status('Loading the space')
  const base='/assets/designs/'+id+'-'+design
  const [data,tour]=design
   ?await Promise.all([fetch(base+'.glb').then(r=>{if(!r.ok)throw new Error(r.status);return r.arrayBuffer()}),fetch(base+'.json').then(r=>r.json())])
   :await Promise.all([read(id,'glb',3),read(id,'json',3)])
  if(dead)return
  const {scene:model}=await new GLTFLoader().parseAsync(data,'')
  if(dead){dispose(model);return}
  cleanup.push(()=>dispose(model))
  if(id==='lobby')await enamel(model,cleanup)
  if(dead)return

  // Renderer and post-processing
  const renderer=new T.WebGLRenderer({antialias:tier==='low',powerPreference:'high-performance'})
  cleanup.push(()=>{renderer.dispose();renderer.forceContextLoss()})
  renderer.outputColorSpace=T.SRGBColorSpace
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate=false
  const canvas=renderer.domElement
  canvas.className='walkView';canvas.tabIndex=0;canvas.setAttribute('aria-label','Interior view. Use W A S D or the arrow keys to walk.')
  ui.root.prepend(canvas)
  let dpr=Math.min(devicePixelRatio,tier==='low'?1.25:1.5)
  const scene=new T.Scene(),cam=new T.PerspectiveCamera(70,1,.05,220)
  cam.rotation.order='YXZ'
  const pmrem=new T.PMREMGenerator(renderer),room=new RoomEnvironment()
  const envMap=pmrem.fromScene(room,.035).texture
  room.traverse(o=>{if(o.isMesh){o.geometry.dispose();o.material.dispose()}})
  pmrem.dispose()
  cleanup.push(()=>envMap.dispose())
  scene.environment=envMap

  // Materials and categories from the "<Space> <Category> <Material>" naming
  const anis=Math.min(8,renderer.capabilities.getMaxAnisotropy())
  const CATS=/(?:^|[\s_])(ProposedFurniture|Furniture|Ceiling|Doors|External|Partitions|Slab|Core|Frames|Decor|Lighting)(?=[\s_\d]|$)/
  const cat=o=>{for(let n=o;n&&n!==model;n=n.parent){const m=n.name.match(CATS);if(m)return m[1]}return ''}
  const leafOf=o=>{for(let n=o;n&&n!==model;n=n.parent)if(/^Door[\s_]\d+$/.test(n.name))return n;return null}
  const meshes=[],solids=[],floors=[],emitters={led:[],glow:[]},glass=[],leaves=new Map()
  model.updateMatrixWorld(true)
  model.traverse(o=>{
   if(!o.isMesh)return
   const kind=cat(o),m=o.material,leaf=leafOf(o)
   if(leaf){if(!leaves.has(leaf))leaves.set(leaf,[]);leaves.get(leaf).push(o)}
   if(kind==='Doors'||o.userData.sign){o.visible=false;return}
   for(const t of ['map','normalMap','roughnessMap'])if(m[t])m[t].anisotropy=anis
   o.castShadow=o.receiveShadow=true
   if(m.name==='Sheer'){Object.assign(m,{transparent:true,depthWrite:false});m.side=T.DoubleSide;o.castShadow=false}
   if(/^Leaf/.test(m.name))m.side=T.DoubleSide
   if(m.name==='Shade'){emitters.glow.push(o);m.userData.base=m.emissiveIntensity||1}
   if(/Glass|IGU/.test(m.name)){
    Object.assign(m,{transparent:true,opacity:.09,roughness:.04,metalness:0,depthWrite:false,envMapIntensity:.25});m.color.set('#d5dedc');m.side=T.DoubleSide
    o.castShadow=false;glass.push(o)
   }
   if(m.name==='LED'){emitters.led.push(o);o.castShadow=false;m.userData.base=m.emissiveIntensity||1}
   if(m.name==='Glow'){emitters.glow.push(o);o.castShadow=false;m.userData.base=m.emissiveIntensity||1}
   if(m.name==='Screen')m.roughness=.18
   if(/Stone|Marble/.test(m.name))m.roughness=Math.min(m.roughness,.32)
   if(kind==='Slab')floors.push(o)
   else if(leaf){}
   else if(kind!=='Ceiling'&&!glass.includes(o)&&m.name!=='Sheer'||kind==='External'||kind==='Partitions')solids.push(o)
   meshes.push(o)
  })
  scene.add(model)
  const box=new T.Box3().setFromObject(model),centre=box.getCenter(new T.Vector3())
  centre.y=0

  // Walkable grid
  ui.status('Measuring the rooms')
  await tick()
  if(dead)return
  const grid=buildGrid(solids,floors,box)
  const doors=hinges(leaves,tour?.doors,grid)

  // Light: sun through the main glazing, fixtures at the LED clusters, sky fill
  ui.status('Setting the light')
  await tick()
  if(dead)return
  const facing=glassSide(glass,centre)
  const sun=new T.DirectionalLight('#fff',1)
  sun.castShadow=true
  const span=Math.max(box.max.x-box.min.x,box.max.z-box.min.z)*.75+2
  Object.assign(sun.shadow.camera,{left:-span,right:span,top:span,bottom:-span,near:.5,far:span*2+60})
  sun.shadow.mapSize.setScalar(tier==='low'?1024:2048)
  sun.shadow.bias=-.0003;sun.shadow.normalBias=.025;sun.shadow.radius=3
  sun.target.position.copy(centre);scene.add(sun,sun.target)
  const hemi=new T.HemisphereLight('#fff','#000',1);scene.add(hemi)
  const ceiling=emitters.led.length?avgY(emitters.led)-.12:2.75
  const lamps=fixtures(emitters.led,grid,tier==='low'?6:10).map(p=>{const l=new T.PointLight('#ffe8cc',1,0,2);l.position.set(p.x,ceiling,p.z);l.userData.share=p.w;scene.add(l);return l})
  for(const p of fixtures(emitters.glow,null,3)){const l=new T.PointLight('#ffb36b',1,0,2);l.position.set(p.x,p.y-.15,p.z);l.userData.share=p.w*.35;l.userData.glow=true;scene.add(l);lamps.push(l)}
  const skies=Object.fromEntries(Object.keys(MOODS).map(k=>[k,sky(k,facing)]))
  cleanup.push(()=>Object.values(skies).forEach(t=>t.dispose()))

  let composer=null,ao=null,bloom=null
  if(tier!=='low'){
   const target=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,samples:4})
   composer=new EffectComposer(renderer,target)
   composer.addPass(new RenderPass(scene,cam))
   ao=new GTAOPass(scene,cam,1,1)
   ao.updateGtaoMaterial({radius:.45,distanceExponent:1.4,thickness:1.2,scale:1.1,samples:12,distanceFallOff:1})
   ao.updatePdMaterial({lumaPhi:10,depthPhi:2,normalPhi:3,radius:5,rings:2,samples:12})
   ao.blendIntensity=.9
   composer.addPass(ao)
   bloom=new UnrealBloomPass(new T.Vector2(1,1),.1,.3,1.1)
   composer.addPass(bloom)
   composer.addPass(new OutputPass())
   cleanup.push(()=>{for(const p of composer.passes)p.dispose?.();composer.dispose()})
  }

  // Lighting state with smooth transitions
  let mood='day',lightsOn=true
  const now={},from={},goal={},mix={t:1}
  const lerpable=['sun','elev','turn','hemi','env','led','lamp','exposure','bloom']
  const colors=['sunColor','sky','ground']
  function target(){const m=MOODS[mood];for(const k of lerpable)goal[k]=m[k];for(const k of colors)goal[k]=new T.Color(m[k]);if(!lightsOn){goal.led=.02;goal.lamp=0}}
  target();for(const k of lerpable)now[k]=goal[k];for(const k of colors)now[k]=goal[k].clone()
  function setMood(next,lights=lightsOn){
   mood=next;lightsOn=lights
   for(const k of lerpable)from[k]=now[k];for(const k of colors)from[k]=now[k].clone()
   target();mix.t=reduce?1:0
   scene.background=skies[mood];scene.backgroundIntensity=mood==='night'?.55:1
   ui.mood(mood,lightsOn);ui.root.dataset.mood=mood
   if(reduce)step(1)
   dirty=true
  }
  function step(t){
   const e=t*t*(3-2*t)
   for(const k of lerpable)now[k]=from[k]===undefined?goal[k]:from[k]+(goal[k]-from[k])*e
   for(const k of colors)now[k]=from[k]?from[k].clone().lerp(goal[k],e):goal[k].clone()
   apply()
  }
  function apply(){
   const elev=T.MathUtils.degToRad(now.elev),a=Math.atan2(facing.z,facing.x)+now.turn
   const d=new T.Vector3(Math.cos(a)*Math.cos(elev),Math.sin(elev),Math.sin(a)*Math.cos(elev))
   sun.position.copy(centre).addScaledVector(d,span+30);sun.intensity=now.sun;sun.color.copy(now.sunColor);sun.visible=now.sun>.01
   hemi.color.copy(now.sky);hemi.groundColor.copy(now.ground);hemi.intensity=now.hemi
   scene.environmentIntensity=now.env
   for(const o of [...emitters.led,...emitters.glow])o.material.emissiveIntensity=o.material.userData.base*now.led*(o.material.name==='Glow'?1.2:1)
   for(const l of lamps){l.intensity=now.lamp*l.userData.share*(l.userData.glow?1.3:1);l.visible=l.intensity>.01}
   renderer.toneMappingExposure=now.exposure
   if(bloom)bloom.strength=now.bloom
   renderer.shadowMap.needsUpdate=true
  }

  // Player
  const places=placesFrom(tour,grid)
  const start=resume?.x!==undefined?resume:places[0]||{x:centre.x,z:centre.z,yaw:0}
  const spot=grid.nearest(start.x,start.z)
  me={x:spot.x,z:spot.z,yaw:start.yaw||0,pitch:resume?.pitch??-.04,vx:0,vz:0,stride:0,bob:0}
  const body=avatar(tier!=='low')
  scene.add(body.legs,cam);cam.add(body.arms)
  cleanup.push(()=>body.dispose())
  let showBody=true,nudged=0
  let route=null,dirty=true,locked=false,lastMove=0
  const keys=new Set(),stick={x:0,y:0}
  ui.places(places,i=>go(places[i]))
  ui.map(grid,places,(x,z)=>go({x,z}))
  setMood(MOODS[resume?.mood]?resume.mood:'day')
  ui.root.dataset.doors=doors.length

  // Doors: click a leaf to swing it away from you; routes open doors on the way
  const leafParts=doors.flatMap(d=>d.parts)
  function swing(d){if(d.out){const a=1.62,dx=d.axis.x*Math.cos(a)+d.axis.z*Math.sin(a),dz=-d.axis.x*Math.sin(a)+d.axis.z*Math.cos(a);return dx*d.out.x+dz*d.out.z>0?1:-1}
   const c=d.hinge.clone().addScaledVector(d.axis,d.width/2),px=me.x-c.x,pz=me.z-c.z,a=1.62
   const dx=d.axis.x*Math.cos(a)+d.axis.z*Math.sin(a),dz=-d.axis.x*Math.sin(a)+d.axis.z*Math.cos(a)
   return dx*px+dz*pz>0?-1:1}
  function toggle(d,open=d.goal===0){
   const set=[d,d.mate].filter(Boolean)
   if(!open&&set.some(x=>{const i=grid.cell(me.x,me.z);return i>=0&&grid.doorAt[i]===x.k})){ui.toast('Step out of the doorway first');return}
   for(const x of set){if(open&&x.angle<.02)x.sign=swing(x);x.goal=open?1:0}
   if(open)body.reach()
   dirty=true
  }
  let doorTargets=null
  function doorHit(x,y,range=7){
   const r=canvas.getBoundingClientRect()
   ndc.set((x-r.left)/r.width*2-1,1-(y-r.top)/r.height*2);ray.setFromCamera(ndc,cam)
   doorTargets||=pickable.concat(leafParts.filter(o=>glass.includes(o)))
   const hit=ray.intersectObjects(doorTargets,false).find(h=>h.object.visible)
   return hit&&hit.distance<range?doors.find(d=>d.parts.includes(hit.object))||null:null
  }
  function animateDoors(dt){
   let moving=false
   for(const d of doors){
    if(d.angle===d.goal)continue
    d.angle=d.goal>d.angle?Math.min(d.goal,d.angle+dt/.75):Math.max(d.goal,d.angle-dt/.75)
    const e=d.angle*d.angle*(3-2*d.angle)
    d.node.rotation.y=d.base+d.sign*1.62*e
    grid.shut[d.k]=d.angle<.45?1:0
    moving=true
   }
   if(moving)ui.root.dataset.open=doors.filter(d=>d.angle>.5).length
   if(moving){dirty=true;renderer.shadowMap.needsUpdate=true}
  }

  function go(p){
   const goalCell=grid.nearest(p.x,p.z)
   if(!goalCell)return
   const path=grid.route(me.x,me.z,goalCell.x,goalCell.z)
   if(!path){ui.toast('No route to that spot');return}
   if(reduce){me.x=goalCell.x;me.z=goalCell.z;if(p.yaw!==undefined)me.yaw=p.yaw;dirty=true;return}
   route={points:path,i:1,yaw:p.yaw}
  }

  // Input
  const clickTimer={id:0}
  on(window,'keydown',e=>{
   if(e.target.closest?.('.walkTop,.walkPlaces')&&/Enter| /.test(e.key))return
   if(e.key==='Escape'&&!locked){e.preventDefault();close();return}
   if(e.key==='Tab'){trap(e,ui.root);return}
   const k=e.code
   if(/^Digit[1-9]$/.test(k)&&places[+k.slice(5)-1]){go(places[+k.slice(5)-1]);return}
   if(k==='KeyL'){setMood(mood,!lightsOn);return}
   if(k==='KeyF'||k==='KeyO'){const r=canvas.getBoundingClientRect(),door=doorHit(r.left+r.width/2,r.top+r.height/2)||nearDoor();if(door)toggle(door);else ui.toast('No door within reach');return}
   if(k==='KeyH'){showBody=!showBody;body.arms.visible=body.legs.visible=showBody;dirty=true;return}
   if(k==='KeyN'){const order=Object.keys(MOODS);setMood(order[(order.indexOf(mood)+1)%order.length]);return}
   if(/^(KeyW|KeyA|KeyS|KeyD|KeyQ|KeyE|Arrow\w+|ShiftLeft|ShiftRight)$/.test(k)){e.preventDefault();keys.add(k);route=null;ui.hint(false)}
  })
  on(window,'keyup',e=>keys.delete(e.code))
  on(window,'blur',()=>keys.clear())
  on(document,'pointerlockchange',()=>{locked=document.pointerLockElement===canvas;ui.root.classList.toggle('locked',locked);ring.visible=false;dirty=true})
  on(document,'mousemove',e=>{if(!locked)return;look(-e.movementX*.0022,-e.movementY*.0022)})
  let drag=null,lastTap=0
  on(canvas,'pointerdown',e=>{
   if(locked||e.button>0)return
   drag={id:e.pointerId,x:e.clientX,y:e.clientY,sx:e.clientX,sy:e.clientY,moved:false}
   canvas.setPointerCapture(e.pointerId)
  })
  on(canvas,'pointermove',e=>{
   if(drag&&drag.id===e.pointerId){
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y
    drag.x=e.clientX;drag.y=e.clientY
    if(Math.hypot(e.clientX-drag.sx,e.clientY-drag.sy)>6){drag.moved=true;ui.hint(false)}
    if(drag.moved)look(dx*(touch?.005:.0035),dy*(touch?.005:.0035))
    return
   }
   if(!locked&&e.pointerType==='mouse'){hover.x=e.clientX;hover.y=e.clientY;hover.on=true;dirty=true}
  })
  on(canvas,'pointerleave',()=>{hover.on=false;ring.visible=false;dirty=true})
  const up=e=>{
   if(!drag||drag.id!==e.pointerId)return
   const tap=!drag.moved;drag=null
   if(!tap||e.type==='pointercancel')return
   const door=doorHit(e.clientX,e.clientY)
   if(door){clearTimeout(clickTimer.id);toggle(door);return}
   if(e.pointerType!=='mouse'){
    const t=performance.now()
    if(t-lastTap<320){lastTap=0;walkTo(e.clientX,e.clientY)}else lastTap=t
    return
   }
   clearTimeout(clickTimer.id)
   clickTimer.id=setTimeout(()=>{if(!dead&&!touch&&canvas.requestPointerLock)canvas.requestPointerLock()?.catch?.(()=>{})},260)
  }
  on(canvas,'pointerup',up);on(canvas,'pointercancel',up)
  on(canvas,'dblclick',e=>{clearTimeout(clickTimer.id);walkTo(e.clientX,e.clientY)})
  on(canvas,'click',()=>{if(locked){const r=canvas.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,door=doorHit(x,y);if(door)toggle(door);else walkTo(x,y)}})
  on(canvas,'wheel',e=>{e.preventDefault();cam.userData.fov=T.MathUtils.clamp((cam.userData.fov||0)+e.deltaY*.02,-22,14);dirty=true},{passive:false})
  ui.stick((x,y)=>{stick.x=x;stick.y=y;if(x||y){route=null;ui.hint(false)}})
  function nearDoor(){let best=null,bd=1.8;for(const d of doors){const c=d.hinge.clone().addScaledVector(d.axis,d.width/2),dist=Math.hypot(c.x-me.x,c.z-me.z),f=((c.x-me.x)*-Math.sin(me.yaw)+(c.z-me.z)*-Math.cos(me.yaw))/(dist||1);if(dist<bd&&f>.2){bd=dist;best=d}}return best}
  function look(dx,dy){me.yaw+=dx;me.pitch=T.MathUtils.clamp(me.pitch+dy,-1.3,1.25);route&&(route.yaw=undefined);dirty=true}

  // Floor picking
  const ray=new T.Raycaster(),ndc=new T.Vector2(),hover={x:0,y:0,on:false}
  const pickable=meshes.filter(o=>!glass.includes(o))
  const ring=new T.Mesh(new T.RingGeometry(.17,.21,40).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:'#ffffff',transparent:true,opacity:.75,depthWrite:false}))
  ring.renderOrder=3;ring.visible=false;scene.add(ring)
  cleanup.push(()=>{ring.geometry.dispose();ring.material.dispose()})
  function floorAt(x,y){
   const r=canvas.getBoundingClientRect()
   ndc.set((x-r.left)/r.width*2-1,1-(y-r.top)/r.height*2)
   ray.setFromCamera(ndc,cam)
   const hit=ray.intersectObjects(pickable,false).find(h=>h.object.visible)
   if(!hit||!hit.face)return null
   const n=hit.face.normal.clone().transformDirection(hit.object.matrixWorld)
   if(n.y<.85||hit.point.y>.3||!grid.reach(hit.point.x,hit.point.z))return null
   return hit.point
  }
  function walkTo(x,y){const p=floorAt(x,y);if(p){go({x:p.x,z:p.z});ui.hint(false)}else ui.toast('Choose a clear patch of floor')}

  // Frame loop
  function resize(){
   const w=ui.root.clientWidth,h=ui.root.clientHeight
   renderer.setPixelRatio(dpr);renderer.setSize(w,h,false)
   if(composer){composer.setPixelRatio(dpr);composer.setSize(w,h)}
   cam.aspect=w/h;dirty=true
  }
  const ro=new ResizeObserver(resize);ro.observe(ui.root);cleanup.push(()=>ro.disconnect())
  resize()
  let last=performance.now(),slow=0,frames=0
  function loop(t){
   frame=requestAnimationFrame(loop)
   if(document.hidden)return
   const dt=Math.min(.05,(t-last)/1000);last=t
   if(mix.t<1){mix.t=Math.min(1,mix.t+dt/1.4);step(mix.t);dirty=true}
   animateDoors(dt)
   move(dt)
   if(hover.on&&!drag&&!locked&&dirty){const door=doors.length&&doorHit(hover.x,hover.y),p=door?null:floorAt(hover.x,hover.y);canvas.style.cursor=door?'pointer':'';ring.visible=!!p;if(p)ring.position.set(p.x,p.y+.012,p.z)}
   else if(locked&&dirty&&frames%3===0){const r=canvas.getBoundingClientRect(),p=floorAt(r.left+r.width/2,r.top+r.height/2);ring.visible=!!p;if(p)ring.position.set(p.x,p.y+.012,p.z)}
   if(!dirty)return
   dirty=false;frames++
   cam.position.set(me.x,EYE+me.bob,me.z)
   cam.rotation.set(me.pitch,me.yaw,0)
   const speed=Math.hypot(me.vx,me.vz)
   body.update(me,speed,dt,me.pitch)
   if(speed>.05&&tier!=='low'&&frames%2===0)renderer.shadowMap.needsUpdate=true
   const fov=(cam.aspect<1?72:62)+(cam.userData.fov||0)
   if(cam.fov!==fov){cam.fov=fov;cam.updateProjectionMatrix()}
   const t0=performance.now()
   if(composer)composer.render(dt);else renderer.render(scene,cam)
   ui.player(me)
   ui.root.dataset.x=me.x.toFixed(2);ui.root.dataset.z=me.z.toFixed(2);ui.root.dataset.frames=frames
   // Keep motion smooth on weaker GPUs: drop AO, then resolution
   const cost=performance.now()-t0
   if(cost>22&&++slow>20){slow=0;if(ao?.enabled)ao.enabled=false;else if(dpr>.75){dpr=Math.max(.75,dpr-.25);resize()}}
   else if(cost<12)slow=Math.max(0,slow-1)
  }
  function move(dt){
   let f=0,s=0,turn=0
   if(keys.has('KeyW')||keys.has('ArrowUp'))f+=1
   if(keys.has('KeyS')||keys.has('ArrowDown'))f-=1
   if(keys.has('KeyD'))s+=1
   if(keys.has('KeyA'))s-=1
   if(keys.has('ArrowLeft')||keys.has('KeyQ'))turn+=1
   if(keys.has('ArrowRight')||keys.has('KeyE'))turn-=1
   f-=stick.y;s+=stick.x
   if(turn){me.yaw+=turn*dt*1.9;dirty=true}
   const len=Math.hypot(f,s)
   if(len>1){f/=len;s/=len}
   const speed=keys.has('ShiftLeft')||keys.has('ShiftRight')?HURRY:WALK
   let tx=0,tz=0
   if(route&&route.i>=route.points.length){
    if(route.yaw===undefined||Math.abs(angle(route.yaw-me.yaw))<.01)route=null
    else{me.yaw+=angle(route.yaw-me.yaw)*Math.min(1,dt*5);dirty=true}
   }
   if(route&&route.i<route.points.length){
    const p=route.points[route.i],dx=p.x-me.x,dz=p.z-me.z,d=Math.hypot(dx,dz)
    if(d<.06)route.i++
    else{
     let hold=false
     for(let s=.1;s<Math.min(1.1,d);s+=.05){const i=grid.cell(me.x+dx/d*s,me.z+dz/d*s),k=i>=0?grid.doorAt[i]:0
      if(!k)continue
      const door=doors[k-1];if(door.goal===0)toggle(door,true)
      if(door.angle<.55&&s<.5)hold=true
      break}
     const pace=hold?0:Math.min(ROUTE,d*4)
     tx=dx/d*pace;tz=dz/d*pace
     const want=Math.atan2(-dx,-dz)
     me.yaw+=angle(want-me.yaw)*Math.min(1,dt*(d>.5?4:1.5))
     me.pitch+=(-.04-me.pitch)*Math.min(1,dt*3)
    }
   }else{
    const sin=Math.sin(me.yaw),cos=Math.cos(me.yaw)
    tx=(-sin*f+cos*s)*speed;tz=(-cos*f-sin*s)*speed
   }
   const k=1-Math.exp(-dt*(tx||tz?9:12))
   me.vx+=(tx-me.vx)*k;me.vz+=(tz-me.vz)*k
   const v=Math.hypot(me.vx,me.vz)
   if(v<.004){me.vx=me.vz=0;if(me.bob){me.bob*=.8;if(Math.abs(me.bob)<.0005)me.bob=0;dirty=true}return}
   const nx=me.x+me.vx*dt,nz=me.z+me.vz*dt
   if(route){me.x=nx;me.z=nz}
   else if(grid.step(me.x,me.z,nx,nz)){me.x=nx;me.z=nz}
   else if(grid.step(me.x,me.z,nx,me.z)){me.x=nx;me.vz*=.5}
   else if(grid.step(me.x,me.z,me.x,nz)){me.z=nz;me.vx*=.5}
   else{me.vx=me.vz=0
    const i=grid.cell(nx,nz);if(i>=0&&grid.doorAt[i]&&grid.shut[grid.doorAt[i]]&&performance.now()-nudged>2500){nudged=performance.now();ui.toast(touch?'Tap the door to open it':'Click the door or press F to open it')}}
   if(!reduce){me.stride+=v*dt*5.6;me.bob=Math.sin(me.stride)*.016*Math.min(1,v/WALK)}
   lastMove=performance.now();dirty=true
  }

  ui.mood(mood,lightsOn,{pick:m=>setMood(m),lights:()=>setMood(mood,!lightsOn)})
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();ui.toast('The graphics context was lost');setTimeout(close,900)})
  ui.status('Compiling materials')
  await renderer.compileAsync(scene,cam).catch(()=>{})
  if(dead)return
  frame=requestAnimationFrame(loop)
  requestAnimationFrame(()=>requestAnimationFrame(()=>{if(!dead){ui.root.classList.add('ready');ui.root.dataset.state='ready';canvas.focus({preventScroll:true})}}))
  void lastMove
 }catch(error){
  console.error(error)
  if(!dead){ui.status('This walkthrough could not load. Close and try again.');ui.root.dataset.state='failed'}
 }
 return session?.api
}

// ---------- geometry helpers ----------

function buildGrid(solids,floors,box){
 const minX=box.min.x-.5,minZ=box.min.z-.5
 const W=Math.ceil((box.max.x-box.min.x+1)/CELL),H=Math.ceil((box.max.z-box.min.z+1)/CELL),N=W*H
 const solid=new Uint8Array(N),floor=new Uint8Array(N)
 const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),ab=new T.Vector3(),ac=new T.Vector3()
 function each(mesh,fn){
  const g=mesh.geometry,p=g.attributes.position,idx=g.index,m=mesh.matrixWorld,count=idx?idx.count:p.count
  for(let i=0;i<count;i+=3){
   a.fromBufferAttribute(p,idx?idx.getX(i):i).applyMatrix4(m)
   b.fromBufferAttribute(p,idx?idx.getX(i+1):i+1).applyMatrix4(m)
   c.fromBufferAttribute(p,idx?idx.getX(i+2):i+2).applyMatrix4(m)
   fn()
  }
 }
 function fill(mask,pad){
  const x0=Math.max(0,Math.floor((Math.min(a.x,b.x,c.x)-pad-minX)/CELL)),x1=Math.min(W-1,Math.floor((Math.max(a.x,b.x,c.x)+pad-minX)/CELL))
  const z0=Math.max(0,Math.floor((Math.min(a.z,b.z,c.z)-pad-minZ)/CELL)),z1=Math.min(H-1,Math.floor((Math.max(a.z,b.z,c.z)+pad-minZ)/CELL))
  for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++){
   const i=z*W+x;if(mask[i])continue
   if(triDist(minX+(x+.5)*CELL,minZ+(z+.5)*CELL,a.x,a.z,b.x,b.z,c.x,c.z)<=pad)mask[i]=1
  }
 }
 for(const o of floors)each(o,()=>{
  const ny=ab.subVectors(b,a).cross(ac.subVectors(c,a)).normalize().y
  if(Math.abs(ny)>.8&&Math.max(a.y,b.y,c.y)<.25&&Math.min(a.y,b.y,c.y)>-.35)fill(floor,.001)
 })
 for(const o of solids){if(!o.visible)continue;each(o,()=>{
  const lo=Math.min(a.y,b.y,c.y),hi=Math.max(a.y,b.y,c.y)
  if(hi>.2&&lo<1.75)fill(solid,CELL*.55)
 })}
 // Chamfer distance (in metres) to the nearest obstacle
 const dist=new Float32Array(N).fill(1e3),D=CELL,DD=CELL*Math.SQRT2
 for(let i=0;i<N;i++)if(solid[i])dist[i]=0
 for(let z=0;z<H;z++)for(let x=0;x<W;x++){const i=z*W+x;let d=dist[i]
  if(x>0)d=Math.min(d,dist[i-1]+D);if(z>0){d=Math.min(d,dist[i-W]+D);if(x>0)d=Math.min(d,dist[i-W-1]+DD);if(x<W-1)d=Math.min(d,dist[i-W+1]+DD)}dist[i]=d}
 for(let z=H-1;z>=0;z--)for(let x=W-1;x>=0;x--){const i=z*W+x;let d=dist[i]
  if(x<W-1)d=Math.min(d,dist[i+1]+D);if(z<H-1){d=Math.min(d,dist[i+W]+D);if(x<W-1)d=Math.min(d,dist[i+W+1]+DD);if(x>0)d=Math.min(d,dist[i+W-1]+DD)}dist[i]=d}
 let floorCells=0;for(let i=0;i<N;i++)floorCells+=floor[i]
 const useFloor=floorCells>N*.05
 const open=new Uint8Array(N),tight=new Uint8Array(N)
 for(let i=0;i<N;i++){const f=!useFloor||floor[i];open[i]=dist[i]>=RADIUS&&f?1:0;tight[i]=dist[i]>=TIGHT&&f?1:0}
 const cell=(x,z)=>{const cx=Math.floor((x-minX)/CELL),cz=Math.floor((z-minZ)/CELL);return cx<0||cz<0||cx>=W||cz>=H?-1:cz*W+cx}
 const free=(x,z)=>{const i=cell(x,z);return i>=0&&open[i]===1}
 // Walking: clear cells, or any step that does not move closer to an obstacle (lets you leave a tight spot)
 const doorAt=new Int16Array(N),shut=new Uint8Array(64)
 const step=(x0,z0,x,z)=>{const i=cell(x,z);if(i<0||!tight[i])return false;if(doorAt[i]&&shut[doorAt[i]])return false;if(open[i])return true;const j=cell(x0,z0);return j>=0&&dist[i]>=dist[j]-1e-4}
 const reach=(x,z)=>{const i=cell(x,z);return i>=0&&tight[i]===1}
 const at=i=>({x:minX+(i%W+.5)*CELL,z:minZ+(Math.floor(i/W)+.5)*CELL})
 function nearest(x,z){
  let i=cell(x,z)
  if(i<0){x=T.MathUtils.clamp(x,minX,minX+W*CELL-.01);z=T.MathUtils.clamp(z,minZ,minZ+H*CELL-.01);i=cell(x,z)}
  if(tight[i])return {x,z}
  const seen=new Uint8Array(N),q=new Int32Array(N);let h=0,t=0;q[t++]=i;seen[i]=1
  while(h<t){const j=q[h++];if(tight[j])return at(j)
   const jx=j%W,jz=(j-jx)/W
   for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){const nx=jx+dx,nz=jz+dz;if(nx<0||nz<0||nx>=W||nz>=H)continue;const n=nz*W+nx;if(!seen[n]){seen[n]=1;q[t++]=n}}}
  return null
 }
 function clear(x0,z0,x1,z1){const d=Math.hypot(x1-x0,z1-z0),n=Math.ceil(d/(CELL*.5))
  for(let s=1;s<=n;s++){const t=s/n;if(!reach(x0+(x1-x0)*t,z0+(z1-z0)*t))return false}return true}
 function route(x0,z0,x1,z1){
  const s=cell(x0,z0),g=cell(x1,z1)
  if(s<0||g<0||!tight[g])return null
  if(clear(x0,z0,x1,z1))return [{x:x0,z:z0},{x:x1,z:z1}]
  const cost=new Float32Array(N).fill(Infinity),prev=new Int32Array(N).fill(-1),done=new Uint8Array(N)
  const heap=new Heap(),gx=g%W,gz=(g-gx)/W,hd=i=>{const x=i%W,z=(i-x)/W,dx=Math.abs(x-gx),dz=Math.abs(z-gz);return (Math.max(dx,dz)+(Math.SQRT2-1)*Math.min(dx,dz))*CELL}
  cost[s]=0;heap.push(s,hd(s))
  const steps=[[1,0,CELL],[-1,0,CELL],[0,1,CELL],[0,-1,CELL],[1,1,DD],[1,-1,DD],[-1,1,DD],[-1,-1,DD]]
  let found=false,guard=0
  while(heap.size&&guard++<N){
   const i=heap.pop();if(done[i])continue;done[i]=1
   if(i===g){found=true;break}
   const x=i%W,z=(i-x)/W
   for(const [dx,dz,w] of steps){
    const nx=x+dx,nz=z+dz;if(nx<0||nz<0||nx>=W||nz>=H)continue
    const n=nz*W+nx;if(!tight[n]&&n!==s||done[n])continue
    if(dx&&dz&&(!tight[z*W+nx]||!tight[nz*W+x]))continue
    const near=Math.max(0,.55-dist[n])*3
    const c=cost[i]+w*(1+near)
    if(c<cost[n]){cost[n]=c;prev[n]=i;heap.push(n,c+hd(n))}
   }
  }
  if(!found)return null
  const raw=[];for(let i=g;i>=0;i=prev[i])raw.push(at(i))
  raw.reverse();raw[0]={x:x0,z:z0};raw[raw.length-1]={x:x1,z:z1}
  const out=[raw[0]];let k=0
  while(k<raw.length-1){let j=raw.length-1;while(j>k+1&&!clear(raw[k].x,raw[k].z,raw[j].x,raw[j].z))j--;out.push(raw[j]);k=j}
  return out
 }
 return {W,H,minX,minZ,solid,open,free,step,reach,nearest,route,cell,doorAt,shut}
}

class Heap{
 constructor(){this.i=[];this.p=[]}
 get size(){return this.i.length}
 push(i,p){const a=this.i,b=this.p;a.push(i);b.push(p);let n=a.length-1;while(n){const u=(n-1)>>1;if(b[u]<=b[n])break;[a[u],a[n]]=[a[n],a[u]];[b[u],b[n]]=[b[n],b[u]];n=u}}
 pop(){const a=this.i,b=this.p,top=a[0],li=a.pop(),lp=b.pop()
  if(a.length){a[0]=li;b[0]=lp;let n=0
   for(;;){const l=2*n+1,r=l+1;let m=n;if(l<a.length&&b[l]<b[m])m=l;if(r<a.length&&b[r]<b[m])m=r;if(m===n)break;[a[m],a[n]]=[a[n],a[m]];[b[m],b[n]]=[b[n],b[m]];n=m}}
  return top}
}

function triDist(px,pz,ax,az,bx,bz,cx,cz){
 const area=(bx-ax)*(cz-az)-(bz-az)*(cx-ax)
 if(Math.abs(area)>1e-10){
  const d1=(bx-ax)*(pz-az)-(bz-az)*(px-ax),d2=(cx-bx)*(pz-bz)-(cz-bz)*(px-bx),d3=(ax-cx)*(pz-cz)-(az-cz)*(px-cx)
  if(!((d1<0||d2<0||d3<0)&&(d1>0||d2>0||d3>0)))return 0
 }
 return Math.min(seg(px,pz,ax,az,bx,bz),seg(px,pz,bx,bz,cx,cz),seg(px,pz,cx,cz,ax,az))
}
function seg(px,pz,ax,az,bx,bz){const dx=bx-ax,dz=bz-az,l=dx*dx+dz*dz,t=l?Math.max(0,Math.min(1,((px-ax)*dx+(pz-az)*dz)/l)):0;return Math.hypot(px-ax-t*dx,pz-az-t*dz)}
function angle(a){return Math.atan2(Math.sin(a),Math.cos(a))}

// Door leaves: pivot at the hinge (node origin). Closed leaves block their opening cells.
function hinges(leaves,meta,grid){
 const out=[],v=new T.Vector3()
 for(const [node,parts] of leaves){
  const k=out.length+1;if(k>=64)break
  node.updateMatrixWorld(true)
  const hinge=node.getWorldPosition(new T.Vector3())
  // Leaf direction and width from its geometry, in world space
  let far=0,tip=hinge.clone()
  for(const o of parts){const p=o.geometry.attributes.position;for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);v.y=hinge.y;const d=v.distanceTo(hinge);if(d>far){far=d;tip.copy(v)}}}
  const axis=tip.clone().sub(hinge).setY(0).normalize(),width=far
  const info=meta?.find(d=>d.name.replace(/\s/g,'_')===node.name)
  const d={k,node,parts,hinge,axis,width,base:node.rotation.y,angle:0,goal:0,sign:1,glass:!!info?.glass,out:info?.out?new T.Vector3(info.out[0],0,info.out[2]):null}
  const n=Math.ceil(width/(CELL*.5))
  for(let s=0;s<=n;s++){const t=s/n,x=hinge.x+axis.x*width*t,z=hinge.z+axis.z*width*t
   for(let ox=-3;ox<=3;ox++)for(let oz=-3;oz<=3;oz++){if(Math.hypot(ox,oz)*CELL>RADIUS*.95)continue;const i=grid.cell(x+ox*CELL,z+oz*CELL);if(i>=0&&!grid.doorAt[i])grid.doorAt[i]=k}}
  grid.shut[k]=1
  out.push(d)
 }
 // Pair double leaves that share an opening
 for(const a of out)a.mate=out.find(b=>b!==a&&b.hinge.distanceTo(a.hinge)<a.width*2.3&&a.axis.dot(b.axis)<-.9&&a.hinge.clone().addScaledVector(a.axis,a.width).distanceTo(b.hinge.clone().addScaledVector(b.axis,b.width))<.2)||null
 return out
}
function avgY(list){let s=0,n=0;const v=new T.Vector3();for(const o of list){const p=o.geometry.attributes.position;for(let i=0;i<p.count;i+=7){v.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);s+=v.y;n++}}return n?s/n:2.75}

// First-person body: legs and a shadow-only torso in the world, arms attached to the camera
function avatar(shadows){
 const mat=(color,rough=.8)=>new T.MeshStandardMaterial({color,roughness:rough})
 const sleeve=mat('#2f3a46',.9),skin=mat('#c39274',.55),trouser=mat('#34363a',.85),shoe=mat('#1b1a19',.45),sole=mat('#d9d4cb',.7)
 const ghost=new T.MeshBasicMaterial({colorWrite:false,depthWrite:false})
 const all=[sleeve,skin,trouser,shoe,sole,ghost],geos=[]
 const g=x=>{geos.push(x);return x}
 const mesh=(geo,m,cast=true)=>{const o=new T.Mesh(g(geo),m);o.castShadow=cast&&shadows;o.receiveShadow=true;return o}
 // Legs
 const legs=new T.Group(),hipY=.9,parts=[]
 for(const side of [-1,1]){
  const hip=new T.Group();hip.position.set(side*.1,hipY,.01)
  const thigh=mesh(new T.CapsuleGeometry(.068,.34,4,10),trouser);thigh.position.y=-.21;hip.add(thigh)
  const knee=new T.Group();knee.position.y=-.43;hip.add(knee)
  const shin=mesh(new T.CapsuleGeometry(.055,.34,4,10),trouser);shin.position.y=-.2;knee.add(shin)
  const foot=new T.Group();foot.position.y=-.43;knee.add(foot)
  const boot=mesh(new T.BoxGeometry(.1,.075,.27),shoe);boot.position.set(0,0,-.09);foot.add(boot)
  const sl=mesh(new T.BoxGeometry(.104,.02,.275),sole,false);sl.position.set(0,-.045,-.09);foot.add(sl)
  legs.add(hip);parts.push({hip,knee,foot,side})
 }
 // Torso and head only cast shadows, so the camera never sees inside them
 const torso=mesh(new T.CapsuleGeometry(.17,.42,4,12),ghost);torso.scale.set(1,1,.62);torso.position.set(0,1.18,.1);legs.add(torso)
 const head=mesh(new T.SphereGeometry(.11,12,10),ghost);head.position.set(0,1.58,.06);legs.add(head)
 // Arms in camera space: sleeves and hands at the lower edge of the view
 const arms=new T.Group(),hands=[]
 for(const side of [-1,1]){
  const arm=new T.Group();arm.position.set(side*.25,-.33,-.2);arm.scale.setScalar(.62)
  const fore=mesh(new T.CapsuleGeometry(.05,.3,4,10),sleeve,false);fore.rotation.x=-1.15;fore.rotation.z=side*.22;fore.position.set(-side*.03,.06,-.14);arm.add(fore)
  const cuff=mesh(new T.CylinderGeometry(.052,.054,.04,12),sleeve,false);cuff.rotation.x=-1.15;cuff.position.set(-side*.065,.15,-.3);arm.add(cuff)
  const hand=mesh(new T.BoxGeometry(.085,.035,.11),skin,false);hand.position.set(-side*.075,.165,-.37);hand.rotation.set(-.35,side*.15,side*.25);arm.add(hand)
  const thumb=mesh(new T.CapsuleGeometry(.014,.045,3,6),skin,false);thumb.position.set(-side*.115,.17,-.35);thumb.rotation.set(-1.2,0,side*.6);arm.add(thumb)
  arms.add(arm);hands.push(arm)
 }
 for(const o of [arms])o.traverse(m=>{if(m.isMesh)m.renderOrder=5})
 let reach=0
 return {legs,arms,
  reach(){reach=1},
  update(me,v,dt,pitch){
   legs.position.set(me.x,0,me.z);legs.rotation.y=me.yaw
   const amp=Math.min(1,v/1.45),ph=me.stride*.5
   for(const p of parts){const s=Math.sin(ph+(p.side>0?Math.PI:0))
    p.hip.rotation.x=s*.42*amp
    p.knee.rotation.x=Math.max(0,Math.cos(ph+(p.side>0?Math.PI:0)))*.7*amp
    p.foot.rotation.x=-p.hip.rotation.x*.5-p.knee.rotation.x*.4}
   // Keep the arms low when looking down at the feet, sway with the stride
   const down=Math.max(0,-pitch-.35)
   reach=Math.max(0,reach-dt*2.2)
   const r=Math.sin(Math.min(1,reach)*Math.PI)
   hands.forEach((a,i)=>{const side=i?1:-1,sw=Math.sin(ph+(i?0:Math.PI))*.018*amp
    a.position.set(side*(.2-(i?r*.06:0)),-.255-down*.2+Math.abs(Math.cos(ph))*.006*amp+(i?r*.1:0),-.12+sw-(i?r*.12:0))
    a.rotation.x=(i?r*.5:0)-.12})
  },
  dispose(){geos.forEach(x=>x.dispose());all.forEach(m=>m.dispose())}}
}

// Area-weighted clusters of emissive geometry, merged to a light budget
function fixtures(list,grid,budget){
 const bins=new Map(),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),size=1.6
 for(const o of list){const g=o.geometry,p=g.attributes.position,idx=g.index,count=idx?idx.count:p.count
  for(let i=0;i<count;i+=3){
   a.fromBufferAttribute(p,idx?idx.getX(i):i).applyMatrix4(o.matrixWorld);b.fromBufferAttribute(p,idx?idx.getX(i+1):i+1).applyMatrix4(o.matrixWorld);c.fromBufferAttribute(p,idx?idx.getX(i+2):i+2).applyMatrix4(o.matrixWorld)
   const w=new T.Vector3().subVectors(b,a).cross(new T.Vector3().subVectors(c,a)).length()/2+1e-4
   const x=(a.x+b.x+c.x)/3,y=(a.y+b.y+c.y)/3,z=(a.z+b.z+c.z)/3,key=Math.floor(x/size)+','+Math.floor(z/size)
   const s=bins.get(key)||{x:0,y:0,z:0,w:0};s.x+=x*w;s.y+=y*w;s.z+=z*w;s.w+=w;bins.set(key,s)}}
 let pts=[...bins.values()].map(s=>({x:s.x/s.w,y:s.y/s.w,z:s.z/s.w,w:s.w}))
 if(!pts.length&&grid){
  for(let z=0;z<grid.H;z+=64)for(let x=0;x<grid.W;x+=64){const i=(z+32)*grid.W+x+32;if(z+32<grid.H&&x+32<grid.W&&grid.open[i])pts.push({x:grid.minX+(x+32.5)*CELL,y:2.8,z:grid.minZ+(z+32.5)*CELL,w:1})}
 }
 while(pts.length>budget){
  let best=[0,1,Infinity]
  for(let i=0;i<pts.length;i++)for(let j=i+1;j<pts.length;j++){const d=Math.hypot(pts[i].x-pts[j].x,pts[i].z-pts[j].z);if(d<best[2])best=[i,j,d]}
  const [i,j]=best,p=pts[i],q=pts[j],w=p.w+q.w
  pts[i]={x:(p.x*p.w+q.x*q.w)/w,y:(p.y*p.w+q.y*q.w)/w,z:(p.z*p.w+q.z*q.w)/w,w};pts.splice(j,1)
 }
 const total=pts.reduce((s,p)=>s+p.w,0)||1
 return pts.map(p=>({...p,w:Math.max(.35,Math.sqrt(p.w/total*pts.length))}))
}

// Direction (xz) of the largest outward-facing glazing; sunlight enters from there
function glassSide(glass,centre){
 const bins=[0,0,0,0],a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),n=new T.Vector3(),m=new T.Vector3()
 const dirs=[[1,0],[0,1],[-1,0],[0,-1]]
 for(const o of glass){if(!/External/.test(o.name))continue;const g=o.geometry,p=g.attributes.position,idx=g.index,count=idx?idx.count:p.count
  for(let i=0;i<count;i+=3){
   a.fromBufferAttribute(p,idx?idx.getX(i):i).applyMatrix4(o.matrixWorld);b.fromBufferAttribute(p,idx?idx.getX(i+1):i+1).applyMatrix4(o.matrixWorld);c.fromBufferAttribute(p,idx?idx.getX(i+2):i+2).applyMatrix4(o.matrixWorld)
   n.subVectors(b,a).cross(m.subVectors(c,a));const area=n.length()/2;if(!area)continue;n.normalize()
   const mx=(a.x+b.x+c.x)/3-centre.x,mz=(a.z+b.z+c.z)/3-centre.z
   let best=0,score=-2;for(let k=0;k<4;k++){const s=dirs[k][0]*mx+dirs[k][1]*mz;if(s>score){score=s;best=k}}
   if(Math.abs(n.y)<.3)bins[best]+=area}}
 const k=bins.indexOf(Math.max(...bins))
 return bins[k]?new T.Vector3(dirs[k][0],0,dirs[k][1]):new T.Vector3(-.6,0,.8).normalize()
}

function placesFrom(tour,grid){
 const out=[],seen=new Set()
 for(const k of tour?.keys||[]){
  if(k.position[1]>2.4||/Enquiry/.test(k.label))continue
  const name=k.label.replace(/\d+$/,'').replace(/([a-z])([A-Z])/g,'$1 $2')
  const [x,,z]=k.position,key=name+Math.round(x*2)+','+Math.round(z*2)
  if(seen.has(key))continue;seen.add(key)
  const [qx,qy,qz,qw]=k.quaternion,fx=-(2*(qx*qz+qw*qy)),fz=-(1-2*(qx*qx+qy*qy))
  if(!grid.nearest(x,z))continue
  out.push({name,x,z,yaw:Math.atan2(-fx,-fz)})
 }
 const counts={};for(const p of out)counts[p.name]=(counts[p.name]||0)+1
 const index={};for(const p of out)if(counts[p.name]>1)p.name+=' '+(index[p.name]=(index[p.name]||0)+1)
 return out
}

// ---------- look ----------

function sky(mood,facing){
 const W=1024,H=512,c=document.createElement('canvas');c.width=W;c.height=H
 const g=c.getContext('2d'),rand=mulberry(72)
 const tops={day:['#7fa7d4','#cfe0ef','#eef2f1'],golden:['#5c6f98','#f3b98a','#ffd9a8'],night:['#060b18','#15223a','#36415a']}[mood]
 const grad=g.createLinearGradient(0,0,0,H*.5);grad.addColorStop(0,tops[0]);grad.addColorStop(.75,tops[1]);grad.addColorStop(1,tops[2])
 g.fillStyle=grad;g.fillRect(0,0,W,H*.5)
 // Sun glow, placed where the sun light comes from
 if(mood!=='night'){
  const m=MOODS[mood],a=Math.atan2(facing.z,facing.x)+m.turn,e=T.MathUtils.degToRad(m.elev)
  const d=new T.Vector3(Math.cos(a)*Math.cos(e),Math.sin(e),Math.sin(a)*Math.cos(e))
  const u=(Math.atan2(d.z,d.x)/(2*Math.PI)+.5)*W,v=(.5-Math.asin(d.y)/Math.PI)*H
  for(const off of [-W,0,W]){const r=g.createRadialGradient(u+off,v,0,u+off,v,mood==='golden'?220:150);r.addColorStop(0,mood==='golden'?'#fff1d6':'#ffffff');r.addColorStop(.12,mood==='golden'?'#ffd7a0cc':'#ffffffaa');r.addColorStop(1,'#ffffff00');g.fillStyle=r;g.fillRect(0,0,W,H)}
 }
 // Distant city: layered blocks around the horizon
 const ground={day:'#8f9590',golden:'#5a4c47',night:'#07090d'}[mood]
 g.fillStyle=ground;g.fillRect(0,H*.5,W,H*.5)
 for(const [depth,tone,lit] of [[.06,{day:'#aab7c3',golden:'#a88a86',night:'#121a29'},.12],[.11,{day:'#8d9aa6',golden:'#7a6266',night:'#0b111d'},.22],[.16,{day:'#76828b',golden:'#5a464b',night:'#080c14'},.32]]){
  let x=0
  while(x<W){const w=12+rand()*38,h=(H*depth)*(.35+rand()*.9),y=H*.5-h+H*depth*.35
   g.fillStyle=tone[mood];g.fillRect(x,y,w,H*.5-y+H*depth)
   if(mood!=='day')for(let wy=y+4;wy<H*.5+H*depth*.4;wy+=5)for(let wx=x+2;wx<x+w-2;wx+=4)if(rand()<lit*(mood==='night'?1:.45)){g.fillStyle=rand()<.8?'#ffd9a0':'#cfe6ff';g.globalAlpha=.5+rand()*.5;g.fillRect(wx,wy,2,2);g.globalAlpha=1}
   x+=w+rand()*3}
 }
 const haze=g.createLinearGradient(0,H*.42,0,H*.56);haze.addColorStop(0,'#ffffff00');haze.addColorStop(.5,{day:'#e9eef0aa',golden:'#ffcf9c66',night:'#2a344a55'}[mood]);haze.addColorStop(1,'#ffffff00')
 g.fillStyle=haze;g.fillRect(0,H*.42,W,H*.14)
 const t=new T.CanvasTexture(c);t.mapping=T.EquirectangularReflectionMapping;t.colorSpace=T.SRGBColorSpace
 return t
}
function mulberry(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}

async function enamel(model,cleanup){
 model.traverse(o=>{if(/^72[_ ]?West/i.test(o.name))o.traverse(m=>m.userData.sign=true)})
 const tex=await new T.TextureLoader().loadAsync('/assets/enamel.webp').catch(()=>null)
 if(!tex)return
 tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4
 const plate=new T.Mesh(new T.PlaneGeometry(.826,1.077),new T.MeshStandardMaterial({map:tex,alphaTest:.39,roughness:.38,emissive:0xffffff,emissiveMap:tex,emissiveIntensity:.24}))
 plate.position.set(.053,2.218,5.007);plate.rotation.y=Math.PI/2;model.add(plate)
 cleanup.push(()=>tex.dispose())
}
function dispose(model){model.traverse(o=>{if(!o.isMesh)return;o.geometry.dispose();for(const m of [].concat(o.material)){for(const k of ['map','normalMap','roughnessMap','metalnessMap','emissiveMap','aoMap'])m[k]?.dispose();m.dispose()}})}
const tick=()=>new Promise(r=>setTimeout(r,16))
function trap(e,root){
 const f=[...root.querySelectorAll('button,canvas[tabindex]')].filter(b=>!b.hidden&&b.offsetParent!==null)
 if(!f.length)return
 const i=f.indexOf(document.activeElement)
 e.preventDefault();f[(i+(e.shiftKey?-1:1)+f.length)%f.length].focus()
}

// ---------- interface ----------

function overlay(title,touch,design){
 const root=document.createElement('div')
 root.className='walk'+(touch?' touch':'');root.setAttribute('role','dialog');root.setAttribute('aria-modal','true');root.setAttribute('aria-label','Walkthrough · '+title)
 root.innerHTML=`<div class="walkTop"><div class="walkTitle"><small>Walkthrough · ${design?'Concept design · Illustrative':'Illustrative fit-out'}</small><strong></strong></div><div class="walkDesign" role="group" aria-label="Interior design" hidden></div><div class="walkMood" role="group" aria-label="Lighting"></div><button class="walkLights" aria-pressed="true">Lights on</button><button class="walkBook" hidden>Book a viewing</button><button class="walkClose">Exit <span aria-hidden="true">✕</span></button></div>
<div class="walkLoad" aria-live="polite"><div><i></i><p></p></div></div>
<div class="walkHint">${touch?'Drag to look · Use the pad to walk · Tap a door to open it · Double-tap the floor to go there':'Click to steer with the mouse · W A S D to walk · Click a door or press F to open it · Double-click the floor to go there · H hides your body · Esc to release'}</div>
<div class="walkCross" aria-hidden="true"></div><div class="walkToast" aria-live="polite"></div>
<div class="walkPlaces" role="group" aria-label="Go to"></div>
<div class="walkMapBox"><canvas class="walkMap" aria-label="Plan. Select a point to walk there."></canvas><canvas class="walkMe" aria-hidden="true"></canvas></div>
<div class="walkStick" aria-hidden="true"><i></i></div>`
 const q=s=>root.querySelector(s)
 q('.walkTitle strong').textContent=title
 let toastTimer=0,hinted=true,map=null
 const me=q('.walkMe'),meCtx=me.getContext('2d')
 return {
  root,close:q('.walkClose'),
  status(t){q('.walkLoad p').textContent=t},
  designs(list,current,pick){
   const box=q('.walkDesign');box.hidden=!list.length;box.innerHTML=''
   for(const k of list){const b=document.createElement('button');b.textContent=DESIGNS[k];b.dataset.design=k;b.setAttribute('aria-pressed',k===current);b.onclick=()=>pick(k);box.append(b)}
   root.dataset.design=current||''
  },
  toast(t){const el=q('.walkToast');el.textContent=t;el.classList.add('on');clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove('on'),1800)},
  hint(on){if(hinted===on)return;hinted=on;q('.walkHint').classList.toggle('off',!on)},
  mood(current,lights,handlers){
   const box=q('.walkMood')
   if(handlers){box.innerHTML='';for(const [k,m] of Object.entries(MOODS)){const b=document.createElement('button');b.textContent=m.label;b.dataset.mood=k;b.onclick=()=>handlers.pick(k);box.append(b)}q('.walkLights').onclick=handlers.lights}
   for(const b of box.children)b.setAttribute('aria-pressed',b.dataset.mood===current)
   const l=q('.walkLights');l.setAttribute('aria-pressed',lights);l.textContent=lights?'Lights on':'Lights off'
  },
  places(list,go){const box=q('.walkPlaces');list.forEach((p,i)=>{const b=document.createElement('button');b.innerHTML=`<span aria-hidden="true">${i+1}</span>${p.name}`;b.onclick=()=>go(i);box.append(b)})},
  map(grid,places,go){
   const c=q('.walkMap'),ctx=c.getContext('2d'),img=ctx.createImageData(grid.W,grid.H)
   c.width=me.width=grid.W;c.height=me.height=grid.H;c.dataset.origin=grid.minX.toFixed(3)+','+grid.minZ.toFixed(3)+','+CELL
   for(let i=0;i<grid.W*grid.H;i++){const o=i*4
    if(grid.solid[i]){img.data[o]=16;img.data[o+1]=20;img.data[o+2]=22;img.data[o+3]=235}
    else if(grid.open[i]){img.data[o]=244;img.data[o+1]=244;img.data[o+2]=239;img.data[o+3]=225}
    else{img.data[o]=200;img.data[o+1]=206;img.data[o+2]=204;img.data[o+3]=90}}
   ctx.putImageData(img,0,0)
   ctx.fillStyle='#F58633';for(const p of places){ctx.beginPath();ctx.arc((p.x-grid.minX)/CELL,(p.z-grid.minZ)/CELL,5,0,7);ctx.fill()}
   const box=q('.walkMapBox'),aspect=grid.W/grid.H
   box.style.setProperty('--ar',aspect)
   map=grid
   const pick=e=>{const r=c.getBoundingClientRect();go(grid.minX+(e.clientX-r.left)/r.width*grid.W*CELL,grid.minZ+(e.clientY-r.top)/r.height*grid.H*CELL)}
   c.addEventListener('click',pick)
  },
  player(p){
   if(!map)return
   const x=(p.x-map.minX)/CELL,z=(p.z-map.minZ)/CELL,s=Math.max(map.W,map.H)/34
   meCtx.clearRect(0,0,me.width,me.height)
   meCtx.save();meCtx.translate(x,z);meCtx.rotate(-p.yaw)
   const cone=meCtx.createRadialGradient(0,0,0,0,0,s*3.2);cone.addColorStop(0,'#128B95aa');cone.addColorStop(1,'#128B9500')
   meCtx.fillStyle=cone;meCtx.beginPath();meCtx.moveTo(0,0);meCtx.arc(0,0,s*3.2,-Math.PI/2-.6,-Math.PI/2+.6);meCtx.fill()
   meCtx.fillStyle='#128B95';meCtx.strokeStyle='#fff';meCtx.lineWidth=s*.25;meCtx.beginPath();meCtx.arc(0,0,s*.7,0,7);meCtx.fill();meCtx.stroke()
   meCtx.restore()
  },
  stick(fn){
   const pad=q('.walkStick'),knob=pad.querySelector('i');let id=null
   const set=e=>{const r=pad.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2,max=r.width/2-18
    let dx=e.clientX-cx,dy=e.clientY-cy;const l=Math.hypot(dx,dy);if(l>max){dx*=max/l;dy*=max/l}
    knob.style.transform=`translate(${dx}px,${dy}px)`;fn(dx/max,dy/max)}
   pad.addEventListener('pointerdown',e=>{id=e.pointerId;pad.setPointerCapture(id);set(e)})
   pad.addEventListener('pointermove',e=>{if(e.pointerId===id)set(e)})
   const end=e=>{if(e.pointerId!==id)return;id=null;knob.style.transform='';fn(0,0)}
   pad.addEventListener('pointerup',end);pad.addEventListener('pointercancel',end)
  }
 }
}
