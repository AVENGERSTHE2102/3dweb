batch={};cache={}
def part(g,k,v,f,bevel=0):
 if web and g not in ['DecorativeEmblems','GroundFloor','Roof']:g='Structure'
 if web and k.startswith('IGU'):k='IGU3' if k=='IGU3' else 'IGU0'
 key=(g,k,0 if web else bevel)
 vs,fs=batch.setdefault(key,([],[]));i=len(vs);vs.extend(v);fs.extend(tuple(i+a for a in face) for face in f)
faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(g,k,x,y,z,w,d,h,bv=.008,angle=0):
 assert min(w,d,h)>0,(g,k,w,d,h)
 c=cos(angle);t=sin(angle)
 part(g,k,[(x+c*u-t*v,y+t*u+c*v,z+l*h/2) for l in (-1,1) for u,v in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]],faces,min(bv,.2*min(w,d,h)))
def rod(g,k,a,b,r,n=8,end=None):
 a=Vector(a);b=Vector(b);u=(b-a).normalized();v=u.orthogonal().normalized();w=u.cross(v)
 part(g,k,[tuple(p+rad*(v*cos(j*2*pi/n)+w*sin(j*2*pi/n))) for p,rad in [(a,r),(b,r if end==None else end)] for j in range(n)],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)])
def flush():
 for (g,k,bv),(vs,fs) in batch.items():
  c=env if g=='Environment' else groups[g]
  # Mesh coordinates are local to each storey. Reuse identical assemblies.
  sig=(k,hashlib.sha1(str((vs,fs)).encode()).digest())
  if sig not in cache:
   m=b.data.meshes.new(g+' | '+k);m.from_pydata(vs,[],fs);m.update();m.materials.append(mats[k])
   uv=m.uv_layers.new(name='Metric');scale=2.4 if k!='Walnut' else 1.4
   for poly in m.polygons:
    a=max(range(3),key=lambda i:abs(poly.normal[i]));sign=1 if poly.normal[a]>0 else -1
    for i,j in zip(poly.loop_indices,poly.vertices):
     v=vs[j];uv.data[i].uv=(sign*v[(a+1)%3]/scale,v[(a+2)%3]/scale)
   cache[sig]=m
  o=obj((parent.name+' ' if parent else '')+g+' '+k,cache[sig],c,parent=parent)
  if fc:fc.objects.link(o)
  if bv:
   mod=o.modifiers.new('Fold radius','BEVEL');mod.width=bv;mod.segments=2;mod.harden_normals=True
 batch.clear()
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def pane(g,a,b,y,z,h,n,side=False,clear=False):
 def add(k,x,Y,Z,w,d,H,bv=.004):
  if side:box(g,k,Y,x,Z,d,w,H,bv)
  else:box(g,k,x,Y,Z,w,d,H,bv)
 ticks=seq(a,b,n);w=(b-a)/n
 for j,x in enumerate(ticks):
  if j<n:add('IGU'+str(3 if clear else (j+level+int(abs(a)*2))%3),x+w/2,y,z+h/2,w-.052,.024,h-.045,0)
  add('Ink',x,y,z+h/2,.057 if g!='CentralCurtainWall' else .117,.143,h)
  if not side and g!='Interior':
   add('Basalt' if g!='GroundFloor' else 'Nickel',x,y-.086,z+h/2,.046 if g!='CentralCurtainWall' else .104,.043,h)
   add('Nickel',x+.018,y-.11,z+h/2,.007,.014,h)
 for Z in (z+.035,z+h-.035):add('Ink',(a+b)/2,y,Z,b-a,.19,.07)
 if not web:add('Nickel',(a+b)/2,y,z+.085,b-a,.24,.018)




