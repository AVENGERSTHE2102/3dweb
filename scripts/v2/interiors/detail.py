def pot(g,x,y,z,r=.33):
 rod(g,'Smoke',(x,y,z),(x,y,z+1.64*r),r*.62,26,r)
 rod(g,'Satin brass',(x,y,z+1.6*r),(x,y,z+1.65*r),r*1.01,26)
 rand=random.Random(int(100*x+321*y))
 for j in range(12 if web else 43):
  t=j/43;a=j*2.4;D=Vector((cos(a),sin(a),0));V=Vector((-sin(a),cos(a),0));Z=Vector((0,0,1));p=Vector((x,y,z+1.64*r))
  h=r*(1.55+2.25*t)*rand.uniform(.83,1.18);w=r*(2.1-1.71*t)*rand.uniform(.73,1.1)
  vs=[];fs=[]
  for k in range(8):
   u=k/7;m=p+D*(u**1.33*w)+Z*(h*u-r*(1.45-t)*u**4)
   width=r*(.022+.24*sin(pi*u)**.72);vs.extend([m-V*width,m+Z*.37*width,m+V*width])
   if k:
    for idx in [3*k,3*k+1]:fs.append((idx-3,idx-2,idx+1,idx))
  part(g,'Spruce' if j%3 else 'Olive',vs,fs)
def floor_detail(i):
 rand=random.Random(700+i)
 if web:
  box(I,'Oat',0,9.9,.007,27.4,17.1,.014)
  if i%2:pot(I,2.14,1.08,.016,.32)
  for x in [-8.55,.98,5.46,10.3]:chair(x,1.43,-1)
  return
 for x in [-12,-7,-2,4,11]:
  for y in [2.34,5.42]:
   rod(I,'Ink',(x,y,3.123),(x,y,3.159),.083,12)
   rod(I,'LED',(x,y,3.118),(x,y,3.123),.056,12)
 for x in seq(-13.2,13.2,22):box(I,'Oat',x,5,3.151,.013,7.18,.01)
 for y in seq(1.45,8.56,6):box(I,'Oat',0,y,3.15,27,.013,.013)
 box(I,'Oat',0,9.9,.007,27.4,17.1,.014)
 for x in [-11.8,-7,3.5,11.14]:
  if rand.random()<.48:
   w=rand.uniform(.98,1.63);h=rand.uniform(.39,1.05)
   box(I,'Linen',x,1.47,3.15-h/2,w,.025,h)
   box(I,'Nickel',x,1.47,3.15-h,w,.049,.043)
  for u in [-.91,0,.91]:
   X=x+u
   box(I,'Smoke',X,6.7,.53,.9,.52,1.04)
   for z in [.22,.54,.86]:box(I,'Walnut',X,6.405,z,.875,.056,.29)
   if rand.random()<.48:
    for k in range(rand.randint(3,8)):box(I,rand.choice(['Linen','Ink','Weave']),X+k*.048,6.66,1.195,.046,.2,.29)
  if rand.random()<.6:
   box(I,'Ink',x,6.93,1.9,1.82,.082,.96)
   box(I,'Fabric',x,6.881,1.9,1.76,.02,.91)
 for x in [-8.55,-5.52,.98,5.46,10.3]:
  if rand.random()<.72:
   chair(x,1.43,-1)
   box(I,'Nickel',x,1.17,1.24,.085,.038,.31)
   box(I,'Fabric',x,1.16,1.4,.4,.091,.22,.038)
 for x in [-9.5,-4.74,1.48,6.1]:
  if rand.random()<.5:pot(I,x,1.96,.02,.28)
 if i in (1,3,4,7,9):pot(I,2.14,1.08,.016,.32)
def hotel():
 rand=random.Random(731)
 for x in [-6.2,9.4]:
  for u in [-1.75,0,1.75]:
   box(I,'Smoke',x+u,6.55,2.09,1.69,.19,3.79)
   for j in range(5):
    z=.6+j*.713
    box(I,'Walnut',x+u,6.22,z,1.68,.59,.048)
    box(I,'Cove',x+u,6.18,z-.036,1.61,.053,.021)
    if rand.random()<.59:
     for k in range(rand.randint(3,10)):
      h=rand.uniform(.26,.47);box(I,rand.choice(['Linen','Oat','Fabric','Walnut']),x+u-.62+k*.069,6.2,z+.03+h/2,.064,.28,h)
    else:
     a=x+u+rand.uniform(-.47,.47)
     if rand.random()<.5:pot(I,a,6.21,z+.023,.088)
     else:rod(I,rand.choice(['Satin brass','Porcelain']),(a,6.19,z+.027),(a,6.19,z+rand.uniform(.21,.41)),.143,18,.072)
  for u in [-2.59,-.87,.87,2.59]:box(I,'Satin brass',x+u,6.28,2,.041,.65,3.8)
 for x in [-2.43,6.06]:
  for j in range(7):box(I,'Satin brass',x+j*.12,5.8,2.35,.038,.095,4.7)
 for x in [-.77,1.77]:box(G,'Satin brass',x,.54,1.65,.053,.095,3.3)
 for x in [.35,.65]:
  rod(G,'Satin brass',(x,.496,.76),(x,.496,2.16),.026,18)
 for x in [-10.95,10.9]:
  for u in [-.84,.84]:
   box(G,'Satin brass',x+u,1.38,1.38,.04,.05,2.76)
  for h in [1.06,2.73]:box(G,'Satin brass',x,1.38,h,1.71,.052,.046)
  box(G,'Smoke',x,1.7,.63,1.71,.62,.72,.036)
  box(G,'Travertine',x,1.7,1.025,1.81,.67,.09,.018)
  pot(I,x,1.7,1.08,.165)
 for j in range(14):
  box(G,'Nickel',12.86,.405,.23+j*.314,1.54,.11,.036)
 for j in range(3):
  for x in [-11,-5,1,7,13]:
   box(G,'Aisle',x,-1.46-j*.46,-.095-.15*j,.78,.023,.031)
 for x in [2.6,3.23,3.86]:
  for y in [3.19,3.8]:
   h=rand.uniform(1.4,2.16)
   rod(I,'Satin brass',(x,y,h+1.03),(x,y,4.73),.009,8)
   rod(I,'Aisle',(x,y,h+.77),(x,y,h+1.03),.047,16)




