import * as THREE from '../../website/node_modules/three/build/three.module.js'
import {createTour} from './tour.mjs'
import {readFileSync,readdirSync} from 'node:fs'
import assert from 'node:assert/strict'
for (const f of readdirSync('exports').filter(f=>f.endsWith('.glb'))){
 const data=readFileSync('exports/'+f)
 const g=JSON.parse(data.subarray(20,20+data.readUInt32LE(12)))
 const nodes=g.nodes.map(n=>{
   const o=n.mesh!=null?new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshStandardMaterial()):new THREE.Group()
   o.name=THREE.PropertyBinding.sanitizeNodeName(n.name)
   return o
 })
 g.nodes.forEach((n,i)=>n.children?.forEach(c=>nodes[i].add(nodes[c])))
 const root=new THREE.Group()
 g.scenes[0].nodes.forEach(i=>root.add(nodes[i]))
 const path=JSON.parse(readFileSync('cameras/'+f.replace('.glb','.json')))
 const camera=new THREE.PerspectiveCamera()
 const tour=createTour(root,path,camera,THREE)
 for(const k of path.keys){
   tour.seek(k.t)
   const dir=new THREE.Vector3().fromArray(k.target).sub(camera.position).normalize()
   assert(camera.getWorldDirection(new THREE.Vector3()).dot(dir)>.999,f+' '+k.label)
 }
 for(let i=200;i>=0;i--)tour.seek(i/200)
 for(const u of tour.units){
   tour.select(u,true)
   assert(nodes.some(n=>n.visible && n.isMesh && n.parent.name===u))
 }
 tour.select(null)
 tour.layer('Ceiling',false)
 assert(nodes.every(n=>!n.name.includes('Ceiling')||!n.visible))
 tour.dispose()
 assert(nodes.every(n=>n.visible))
 console.log(f,tour.units.length,path.keys.length)
}
