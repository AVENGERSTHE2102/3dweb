# Bent leaf clusters and branching crowns, reused at three scales
rng=random.Random(805)
U=rng.uniform
mat('Bark',(83,70,55),.89)
for j,c in enumerate([(39,59,32),(71,92,34),(97,121,43),(150,149,54)]):mat('Canopy%d'%j,c,.56)
def cluster(index):
 v=[];f=[];shades=[]
 for k in range(47):
  a=U(0,2*pi);d=U(.2,.94);x=cos(a)*d;y=sin(a)*d;z=U(-.55,.58)*(1.2-d*.6)
  for j in range(25):
   l=U(.1,.23);q=U(0,2*pi);t=U(-1,1)
   p=Vector((x+U(-.27,.27),y+U(-.27,.27),z+U(-.19,.19)))
   along=Vector((cos(q),sin(q),t))*l;across=Vector((-sin(q),cos(q),U(-1,1)))*l*.28
   mid=p+along*.52;end=p+along;end.z-=.052
   n=len(v);v.extend([p,mid+across,mid-across,end])
   f.extend([(n,n+2,n+1),(n+1,n+2,n+3)])
   shades.extend([min(3,max(0,int(U(.25,3.6)+z)))]*2)
 m=b.data.meshes.new('Crown sprig '+str(index));m.from_pydata(v,[],f)
 for j in range(4):m.materials.append(mats['Canopy%d'%j])
 m.polygons.foreach_set('material_index',shades);m.update()
 return m
sprigs=[cluster(j) for j in range(4)]
def brush(p,r,h=1):
 o=obj('Terminal foliage',rng.choice(sprigs),env,p);o.rotation_euler=(U(-.4,.4),U(-.4,.4),U(0,6.28));o.scale=(r,r,r*h)
def tree(x,y,h):
 base=Vector((x,y,-.55));trunk=base+Vector((U(-.4,.4),U(-.4,.4),h*.39))
 rod(E,'Bark',base,trunk,.018*h,9,.01*h)
 for j in range(10):
  a=2.4*j;d=h*U(.12,.27)*(1-j*.05);p=trunk+Vector((cos(a)*d,sin(a)*d,h*(.06+.044*j)))
  rod(E,'Bark',trunk,p,.009*h,7,.003*h)
  for k in range(5):
   q=p+Vector((h*U(-.092,.092),h*U(-.092,.092),h*U(.01,.15)))
   rod(E,'Bark',p,q,.0032*h,5,.007)
   brush(q,h*U(.074,.14))
def garden():
 for sign in [-1,1]:
  for j in range(6):
   x=U(19.8,22.1);h=U(9.7,14.1)
   tree(sign*(x+(5.35 if sign<0 else 1.3)),-3.2+j*5.7,h)
  for j in range(21):
   x=sign*(14.96+j*.515)
   for y in [-4.04,-3.47]:brush((x,y,.175),.52,.84)
   if j%4==0:brush((x,-2.73,.62),.96)
  for j in range(21):
   x=sign*U(28,68);y=U(2,56)
   for k in range(11):brush((x+U(-4,4),y+U(-2,2),U(.23,5.73)),U(1.3,2.35),1.4)
 for j in range(88):brush((U(-37,37),U(34,54),U(1,5)),U(1.8,2.6))
 # Low surrounding masonry blocks and windows across the street, out of the hero frustum
 mat('Distance',(66,78,95),.68);mat('Cloud pane',(118,141,160),.19,.54);mat('Occupied',(255,192,108),.46,.12,.83)
 for j in range(-9,10):
  x=j*9.7;y=U(-91,-64);h=rng.randint(2,7)
  box(E,'Distance',x,y,h*1.7,9.5,11,h*3.4,0)
  for k in range(h):
   for u in [-3.2,-1.1,1.1,3.2]:box(E,'Occupied' if U(0,1)<.21 else 'Cloud pane',x+u,y+5.53,1.68+k*3.4,1.67,.08,2.16,0)
 for j in range(-7,8):tree(j*7,-64+U(-1.5,1.5),U(9,19))
 for sign in [-1,1]:
  tree(sign*18.7,9.1,10.65)
  tree(sign*21.2,16.2,14.7)
  tree(sign*23.5,22,14.8)
  for j in range(48):brush((sign*U(17,30),U(23,33),U(3,10)),U(1.4,2.4))




