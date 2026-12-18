// Keys interpolate only on the supplied circulation spine. Yaw is in degrees from -Z.
export const shots={
 lobby:[[.8,14,58,'Entrance'],[1.18,26,56,'Reception'],[1.5,74,58,'Enamel on marble'],[1.82,88,54,'72 West'],[1.97,79,59,'Stone & fluting'],[2.28,37,61,'Lift lobby'],[2.6,43,55,'Lift lobby']],
 'office-01':[[.14,83,63,'Reception'],[.53,106,59,'Reception'],[1.22,119,62,'The return'],[2.08,-18,64,'Cabin threshold'],[2.67,-44,62,'Work area'],[3,-79,57,'Corner desks'],[3.36,-104,61,'Window wall']],
 'office-02':[[.42,4,61,'Entrance'],[.85,-20,59,'Reception'],[1,-68,60,'Studio'],[1.16,-90,60,'Opposing desks'],[1.59,-90,55,'Workstations'],[1.83,-26,58,'Cabin threshold'],[1.96,4,58,'Private cabin']],
 'office-03':[[.55,-85,60,'Reception'],[.94,-36,64,'Meeting room'],[1.48,15,61,'Meeting room'],[1.95,83,58,'Meeting table'],[2,89,64,'Meeting table'],[2.04,26,63,'Open office'],[2.45,-84,57,'Workstations'],[3.6,-85,61,'Workstations'],[4,-36,57,'Cabins']],
 'office-04':[[.58,-95,60,'Reception'],[.96,-61,58,'Meeting room'],[1,-97,62,'Meeting room'],[1.36,-149,61,'Glazed corridor'],[2,-155,64,'Office threshold'],[3,-168,62,'Work area'],[3.92,-95,60,'Window wall'],[4.59,-87,56,'Window desks']],
 'proposed-full-floor':[[.65,-91,64,'Proposed reception'],[1.5,-106,62,'Open floor'],[2,-118,60,'Meeting room'],[2.18,-68,65,'Central circulation'],[2.46,-14,62,'North wing'],[2.88,8,59,'Work area']]
}
export function sample(id,keys,t){
 const frames=shots[id],index=Math.min(Math.floor(t*(frames.length-1)),frames.length-2),u=t*(frames.length-1)-index
 const a=frames[index],b=frames[index+1],mix=(v,w,f)=>v+(w-v)*f,e=u*u*(3-2*u)
 const p=mix(a[0],b[0],u),i=Math.min(keys.length-2,Math.floor(p))
 return {position:keys[i].position.map((v,j)=>mix(v,keys[i+1].position[j],p-i)),yaw:mix(a[1],b[1],e)*Math.PI/180,fov:mix(a[2],b[2],e),caption:(u<.5?a:b)[3]}
}
