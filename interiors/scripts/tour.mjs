// Pass a loaded GLTF scene, JSON from cameras/, a Three PerspectiveCamera and THREE.
// One instance owns one loaded scene. Dispose the controller before disposing its GLTF.
export function createTour(root, path, camera, THREE) {
 const layers = ['External','Doors','Ceiling','Partitions','Core','Furniture','ProposedFurniture','Slab']
 const items=[], units=new Map(), disabled=new Set(), saved=new Map()
 root.traverse(o=>{
   if (/^(Office\d+|Suite)$/.test(o.name)) units.set(o.name,o)
   if (!o.isMesh) return
   let group=o
   while(group && !/^(Office\d+|Suite)$/.test(group.name)) group=group.parent
   items.push({o,group,layer:layers.find(k=>o.name.includes(k)),initial:o.visible})
 })
 let hidden=[],solo=null
 function update() {
   for (const {o,layer,group,initial} of items)
     o.visible=initial && !disabled.has(layer) && !hidden.includes(layer) && (!solo || group===solo)
 }
 function clear(){
   for(const [o,m] of saved){
     for(const mat of [].concat(o.material)) mat.dispose()
     o.material=m
   }
   saved.clear()
 }
 function select(name,isolate=false){
   if(name && !units.has(name)) throw new RangeError(name)
   clear()
   const chosen=units.get(name)
   solo=isolate ? chosen : null
   if(chosen) for(const {o,group} of items) if(group===chosen){
     saved.set(o,o.material)
     function tint(m){
       const copy=m.clone()
       if(copy.emissive) copy.emissive.setHex(0x126e70)
       return copy
     }
     o.material=Array.isArray(o.material)?o.material.map(tint):tint(o.material)
   }
   update()
 }
 const end=new THREE.Vector3(),rotation=new THREE.Quaternion()
 function seek(t){
   const keys=path.keys
   t=Math.min(1,Math.max(0,t))
   const index=keys.findLastIndex(k=>k.t<=t)
   const a=keys[index],b=keys[index+1]||a
   let u=b.cut||a===b?0:(t-a.t)/(b.t-a.t)
   u=u*u*(3-2*u)
   camera.position.fromArray(a.position).lerp(end.fromArray(b.position),u)
   camera.quaternion.fromArray(a.quaternion).slerp(rotation.fromArray(b.quaternion),u)
   camera.fov=a.verticalFOV+(b.verticalFOV-a.verticalFOV)*u
   camera.updateProjectionMatrix()
   if(hidden!==a.hide){hidden=a.hide;update()}
   return a.label
 }
 function layer(name,show){
   if(!layers.includes(name)) throw new RangeError(name)
   if(show){disabled.delete(name);hidden=hidden.filter(k=>k!==name)}
   else disabled.add(name)
   update()
 }
 function dispose(){
   clear()
   for(const {o,initial} of items)o.visible=initial
 }
 seek(0)
 return {seek,select,layer,units:[...units.keys()],dispose}
}
