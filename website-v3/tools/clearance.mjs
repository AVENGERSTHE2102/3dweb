import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import fs from 'node:fs'
import {shots,sample} from '../public/shots.js'
for(const id of ['exterior',...Object.keys(shots)]){
 const b=fs.readFileSync('public/assets/'+id+'.glb'),l=b.readUInt32LE(12),g=JSON.parse(b.subarray(20,20+l))
 g.materials=g.materials.map(m=>({name:m.name,doubleSided:true}))
 const bin=b.subarray(l+28)
 g.buffers[0].uri='data:application/octet-stream;base64,'+bin.toString('base64')
 globalThis.ProgressEvent=class{}
 const {scene}=await new GLTFLoader().parseAsync(JSON.stringify(g),'')
 scene.updateMatrixWorld(true)
 const list=[]
 scene.traverse(o=>{if(o.isMesh&&!o.name.includes('Doors'))list.push(o)})
 const walk=id==='exterior'?[]:JSON.parse(fs.readFileSync('public/assets/'+id+'.json')).keys.filter(k=>/Entrance|Reception|Workstations|Lift/.test(k.label))
 const contact=new Set(),ray=new T.Raycaster()
 let last
 for(let i=0;i<=80;i++){
 const t=i/80,ease=t*t*(3-2*t)
 const point=id==='exterior'?new T.Vector3(-5.4+5.3*ease,1.64,30-26.2*ease):new T.Vector3(...sample(id,walk,t).position)
 if(last){
 const direction=point.clone().sub(last)
 ray.far=direction.length()+.06;ray.set(last,direction.normalize())
 const hit=ray.intersectObjects(list,false)[0];if(hit)contact.add(hit.object.name)
 }
 last=point
 }
 console.log(id,contact.size,[...contact].join(' '))
}
