I='Interior';G='GroundFloor';E='Environment'
def plant(g,x,y,z,r=.33):
 rod(g,'Granite',(x,y,z),(x,y,z+1.7*r),r*.62,16,r)
 for j in range(22 if not web else 6):
  a=j*2.4;d=random.uniform(.6,2)*r;h=random.uniform(2.9,5)*r
  p=(x,y,z+1.58*r);q=(x+d*cos(a),y+d*sin(a),z+h)
  rod(g,'Foliage' if j%3 else 'Lime',p,q,r*.21,5,.005)
def chair(x,y,f=1):
 box(I,'Fabric',x,y,.48,.56,.55,.13,.045)
 box(I,'Fabric',x,y+f*.26,.79,.55,.105,.64,.035)
 if web:
  box(I,'Ink',x,y,.21,.12,.12,.42);return
 rod(I,'Ink',(x,y,.08),(x,y,.44),.046)
 for j in range(5):rod(I,'Ink',(x,y,.13),(x+.27*cos(j*1.257),y+.27*sin(j*1.257),.045),.025)
def office(i):
 for x in [-10.8,-3.24,8.55,12.8]:
  for y in [2,8,15]:box(S,'Cement',x,y,1.65,.48,.48,3.3)
 box(I,'Plaster',0,10.15,3.22,27.5,17.52,.12)
 box(I,'Walnut',0,11,1.61,8,6,3.22)
 for x in [-11.72,-7,3.8,11]:
  y=random.uniform(2.45,3.3)
  box(I,'Plaster',x,7.1,1.6,3.3 if x==-11.72 else random.uniform(3,5),.16,3.2)
  if not web:pane(I,2,6.9,x+2.12,0,3.15,3,True,True)
  for u in [x-1.45,x+1.45]:
   if not web or i%3:box(I,'LED' if random.random()<.7 else 'Cove',u,4.4,3.105,.067,5.46,.052)
  box(I,'Cove',x,6.93,3.1,4,.062,.06)
  if x==3.8 and i%2 or x==-7 and i in [2,6]:
   box(I,'Walnut',x,y+.8,.77,1.2,3.2,.09)
   box(I,'Basalt',x,y+.8,.38,.42,1.8,.76)
   for u in [-.91,.91]:
    for v in [0,.86,1.72]:chair(x+u,y+v)
  else:
   for u in ([x] if web or x==-11.72 else [x-1,x+1]):
    box(I,'Plaster',u,y,.77,1.93,.86,.067)
    for d in [-.8,.8]:box(I,'Basalt',u+d,y,.365,.055,.72,.73)
    u+=random.uniform(-.31,.31)
    box(I,'Ink',u,y,1.16,.68,.079,.4,.009,random.uniform(-.42,.42))
    box(I,'Nickel',u,y,.9,.085,.05,.21)
    chair(u+random.uniform(-.27,.27),y+.72)
 if not web:
  plant(I,-1.08,2.1,0)
  plant(I,6.85,2.1+(i%3),0,.23+i%4*.07)
  for x in [-1.65,1.61,7.13]:
   box(I,'Walnut',x,3.68,.76,1.4,.78,.07)
   for X in [x-.58,x+.58]:box(I,'Ink',X,3.68,.36,.055,.68,.72)
   chair(x,4.4)
  for x in [-9,9]:
   box(I,'Walnut',x,12,.775,3.86,1.47,.09)
   for X in [x-1.6,x+1.6]:box(I,'Ink',X,12,.39,.09,1.22,.78)
   for X in [x-1,x,x+1]:
    chair(X,13);chair(X,11,-1)
  for x in [-12.1,-4,1,7,12]:
   box(I,'LED',x,13.5,3.1,.094,7,.06)
def store():
 box(G,'Travertine',0,9.2,-.29,29,20.4,.58)
 for j in range(3):box(G,'Granite',0,-1.23-j*.46,-.08-.15*j,28.8,.46,.16)
 for i in range(12):box(G,'Basalt',-13.75+2.5*i,-.15,5.445,2.49,2.2,1.51)
 for sign in [-1,1]:
  box(G,'Basalt',sign*14.32,-.09,2.35,1.28,2.22,4.7)
  pane(G,1,19,13.8*sign,0,4.7,9,True,True)
  box(G,'Basalt',13.8*sign,10,5.45,.6,18,1.5)
  box(G,'Travertine',sign*7.86,1,2.4,.93,.86,4.8)
  for i in range(6):box(G,'Nickel',sign*7.86,1,.76*i+.14,.95,.88,.022)
 for side in [-1,1]:
  box(G,'Cement',side*7.65,18.98,2.9,12.2,.24,5.8)
  for j in range(5):
   X=side*(2.78+2.44*j)
   box(G,'Titanium',X,19.13,3.08,2.42,.09,5.46)
   if j in [1,3]:
    for k in range(12):box(G,'Ink',X,19.21,2+k*.12,1.9,.16,.073)
  box(G,'Basalt',side*.76,19.03,1.48,1.498,.12,2.96)
  box(G,'Nickel',side*.13,19.13,1.36,.044,.11,.81)
 box(G,'Basalt',0,18.97,4.38,3.1,.23,2.84)
 box(G,'Basalt',0,19,5.96,28,.53,.46)
 box(G,'Basalt',0,19.63,3.12,4.03,1.44,.18)
 for j in range(3):box(G,'Granite',0,19.63+j*.45,-.075-.15*j,4,.45,.15)
 for a,b,n in [(-13.7,-.75,7),(-.75,1.75,2),(1.75,13.7,6)]:
  if n==2:
   pane(G,a,b,.68,0,3.22,2,False,True);pane(G,a,b,.68,3.22,1.48,2,False,True)
   box(G,'Nickel',.5,.65,.024,2.54,.43,.048)
   for x in [.35,.65]:
    rod(G,'Nickel',(x,.52,.75),(x,.52,2.18),.028,12)
    for z in [.82,2.11]:rod(G,'Nickel',(x,.52,z),(x,.69,z),.026)
  else:pane(G,a,b,.68,0,4.7,n,False,True)
 for x in range(-13,14,2):
  box(G,'Plaster',x,9.5,4.82,1.985,18,.18)
  box(G,'LED',x,5.5,4.703,.061,9.46,.04)
  rod(G,'Ink',(x,-.6,4.64),(x,-.6,4.71),.107,16)
  rod(G,'LED',(x,-.6,4.631),(x,-.6,4.64),.079,16)
 for x in [-12.66,-8.93,-1.76,2.58,7,12.4]:plant(G,x,-.21,0,.37)
 box(I,'Travertine',3,4, .57,5.5,1,1.14,.034)
 box(I,'Walnut',3,4,1.16,5.68,1.12,.066)
 box(I,'LED',3,3.49,.12,5.3,.02,.045)
 box(I,'Travertine',2,7,2.35,8,.33,4.7)
 for x in seq(-1.88,5.88,7):box(I,'Nickel',x,6.824,2.35,.023,.036,4.7)
 for x in seq(.46,5.54,42):box(I,'Walnut',x,3.47,.57,.08,.076,.81)
 for z in [.17,.98]:box(I,'Nickel',3,3.43,z,5.25,.05,.031)
 for x in [1.55,4.2]:
  box(I,'Ink',x,3.95,1.48,.63,.086,.38)
  box(I,'Nickel',x,3.95,1.28,.12,.082,.22)
 for x in [-6.2,9.4]:
  plant(I,x+2.23,5.12,0,.49)
  for X in [x-1.3,x,x+1.3]:
   rod(I,'Ink',(X,3,2.61),(X,3,4.8),.014)
   rod(I,'Nickel',(X,3,2.61),(X,3,2.87),.24,18,.08)
   rod(I,'LED',(X,3,2.6),(X,3,2.61),.19,18)
  box(I,'Walnut',x,7,2.35,6,.28,4.7)
  for j in range(24):box(I,'Walnut',x-2.87+j*.25,6.81,2.35,.086,.17,4.7)
  for u in [-1.4,1.4]:
   box(I,'Leather',x+u,3,.37,1,2.52,.45,.082)
   box(I,'Leather',x+u*1.3,3,.75,.21,2.53,.69,.067)
   for v in [-.8,0,.8]:box(I,'Travertine',x+u,3+v,.61,.77,.77,.13,.05)
  rod(I,'Walnut',(x,3,.45),(x,3,.54),.7,28)
  rod(I,'Basalt',(x,3,0),(x,3,.45),.26,16)
def landscape():
 box(E,'Road',0,-41,-.77,860,68,.32)
 box(E,'Cement',0,242.5,-.78,860,499,.46)
 for x in range(-25,26):
  for j in range(5):box(E,'Granite',x,-6.48+j,-.521,.993,.994,.134)
  box(E,'Cement',x,-7.15,-.551,.993,.29,.19)
  if x%5==0:box(E,'Pearl',x,-11,-.606,2.6,.129,.006)
 for sign in [-1,1]:
  box(E,'Granite',sign*20,-3.63,-.32,10.9,1.53,.38)
  box(E,'Foliage',sign*20,-3.63,.014,10.78,1.43,.34,.06)
  for x in [16,21]:
   X=sign*x
   box(E,'Basalt',X,-5,.26,.17,.17,1.48)
   box(E,'LED',X,-5.092,.32,.094,.018,1.22)
  for j in range(28):plant(E,sign*(15+j*.39),-3.7,-.37,.29)
  for j in range(6):
   X=sign*random.uniform(20.8,23);Y=j*5
   rod(E,'Walnut',(X,Y,-.6),(X,Y,6),.19,9,.09)
   for k in range(32):
    q=(X+random.uniform(-2,2),Y+random.uniform(-2,2),random.uniform(3,11))
    rod(E,'Walnut',(X,Y,3),q,.072,5,.027)
    for l in range(40):
     a=random.random()*6.28;d=random.uniform(0,1.76)
     x=q[0]+cos(a)*d;y=q[1]+sin(a)*d;z=q[2]+random.uniform(-.84,.84)
     rod(E,random.choice(['Foliage','Lime']),(x,y,z),(x+.35*cos(a),y+.35*sin(a),z+.18),.13,4,.004)






