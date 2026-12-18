const sharp=require('sharp'),fs=require('fs'),crypto=require('crypto')
;(async()=>{
const book={}
for(const id of fs.readdirSync('content').filter(f=>f.endsWith('.json')).map(f=>f.slice(0,-5))){
 const plan=require('../content/'+id+'.json')
 const views=id.includes('floor')?['iso','cutaway']:['interior','cutaway','iso']
 for(const v of views)await sharp('../interiors/renders/'+id+'-'+v+'.png').resize({width:v==='interior'?1600:1100,withoutEnlargement:true}).webp({quality:84}).toFile('public/assets/'+id+'-'+v+'.webp')
 book[id]={page:id==='lobby'?'/lobby':id.startsWith('office-')||id.startsWith('proposed')?'/offices/'+id:'/floor-plans',source:'interiors/blender/'+id+'.blend',roots:Object.keys(plan.rooms),...require('../../interiors/reports/'+id+'.json')}
}
for(const id of ['exterior',...Object.keys(book)]){
const b=fs.readFileSync('public/assets/'+id+'.glb'),g=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)))
book[id]={...book[id]||{page:'/ /architecture /explorer',source:'blender/72west-master-v2.blend'},bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex'),materials:g.materials.map(m=>m.name),textures:g.images?.length,primitives:g.meshes.reduce((a,m)=>a+m.primitives.length,0),path:'/assets/'+id+'.glb',camera:id==='exterior'?'exterior.js':'/assets/'+id+'.json'}
}
fs.writeFileSync('inventory.json',JSON.stringify(book,null,2))
})()
