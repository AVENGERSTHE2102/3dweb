import fs from 'node:fs'
import {offices} from './book'
type Pair=[number,number]
export function Diagram({id}:{id:string}){
 const d=JSON.parse(fs.readFileSync('content/'+id+'.json','utf8')) as {rooms:Record<string,Pair[]>,doors:number[][],windows:number[][],partitions:number[][],items:[string,number,number,number,number][]}
 const pts=Object.values(d.rooms).flat(),xs=pts.map(p=>p[0]),ys=pts.map(p=>p[1]),x=Math.min(...xs),y=Math.min(...ys)
 const typical=id==='typical-floor'||id==='ninth-floor'
 return <svg className="drawingV3" viewBox={[x-10,y-10,Math.max(...xs)-x+20,Math.max(...ys)-y+20].join(' ')} aria-label={id.replaceAll('-',' ')+' illustrative diagram'}>
 {Object.entries(d.rooms).map(([k,p])=>{
 const index=Number(k.slice(-2)),office=offices.find(o=>o[0]==='office-'+k.slice(-2))
 const link=typical&&k.startsWith("Office")&&office&&!(id==='ninth-floor'&&index===1)
 const pos=typical&&k.startsWith('Office')?[[0,0],[315,225],[407,205],[542,187],[541,370],[449,397],[398,422]][index]:null
 const shape=<><polygon points={p.map(a=>a.join(',')).join(' ')}/>{pos&&<text x={id==='ninth-floor'?(pos[0]-283)*1.09+295:pos[0]} y={id==='ninth-floor'?(pos[1]-272)*1.09+241:pos[1]}>0{index}</text>}</>
 return link?<a key={k} data-suite={office![0]} href={'/offices/'+office![0]} aria-label={k+' '+office![1]+' sq. ft.'}>{shape}</a>:<g key={k}><title>{k}</title>{shape}</g>
 })}
 {d.items.map(([k,x,y,w,h],i)=><rect key={i} x={x} y={y} width={w} height={h} fill={k==='column'?'#20292d':'#c2cdc9'} pointerEvents="none"/>)}
 {[d.partitions,d.windows,d.doors].map((group,j)=>group.map(([x,y,u,v],i)=><line key={j+'-'+i} x1={x} y1={y} x2={u} y2={v} stroke={['#434849','#128b95','#f58633'][j]} strokeWidth={j===2?3:1.6} pointerEvents="none"/>))}
 </svg>
}
