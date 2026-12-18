def leaf(x,y,z,w,h,side=False):
 global batch
 saved=batch;batch={}
 leaf_local(0,0,0,w,h,side)
 flush()
 o=groups['DecorativeEmblems'].objects[-1];o.location=(x,y,z)
 batch=saved
def leaf_local(x,y,z,w,h,side):
 g='DecorativeEmblems'
 def pt(u,v):return (x,y-u*w,z+v*h) if side else (x+u*w,y,z+v*h)
 def curve(a,b,c,r,n=5):
  last=pt(*a)
  for t in seq(0,1,3 if web else n)[1:]:
   p=pt(*(a[j]*(1-t)**2+2*t*(1-t)*b[j]+t*t*c[j] for j in range(2)))
   rod(g,'Pearl',last,p,r,5 if web else 9);last=p
 r=w*.022
 rod(g,'Pearl',pt(0,-.48),pt(0,.5),r*1.36)
 for d in (-1,1):
  curve((0,-.48),(.57*d,-.38),(.45*d,.055),r,9)
  curve((.45*d,.055),(.4*d,.29),(0,.5),r,9)
  for j,u in enumerate([.45,.46,.406,.213]):
   v=-.36+j*.184
   curve((0,v),(.1*d,v+.148),(d*u,v+.20),r*.88)
   if j==0:curve((0,-.413),(.15*d,-.332),(.31*d,-.319),r*.69)
   if j<3:curve((.22*d,v+.142),(.205*d,v+.206),(.135*d,v+.275),r*.65,3)
L='LeftWing';R='RightWing';C='CentralCurtainWall';F='Facade';S='Structure'
bays=[(L,-13.16,-11.2,2),(L,-10.54,-3.56,6),(L,-2.91,-1.03,2),(R,9,13.17,4)]
piers=[(-14,-13.16),(-11.2,-10.54),(-3.56,-2.91),(-1.03,-.25),(8.15,9),(13.17,14)]
def posts(h,right):
 for a,b in piers:
  if (a>0)==right:
   box(R if right else L,'Basalt',(a+b)/2,.32,h/2,b-a,.82,h-.014,.014)
   if not web:box(F,'Ink',a+.04,-.098,h/2,.018,.02,h)
def office_shell(i):
 box(S,'Cement',0,10.12,-.115,27.6,17.64,.23)
 for a,b in [(-14,-.25),(8.15,14)]:box(S,'Cement',(a+b)/2,.88,-.115,b-a-.2,.87,.23)
 for flag in [True,False]:posts(3.5,flag)
 for j,(g,a,b,n) in enumerate(bays):
  x=(a+b)/2;w=b-a
  pane(g,a,b,.632,0,3.5,n)
  for X in (a+.044,b-.044):
   box(g,'Ink',X,.24,1.75,.085,.66,3.49)
   box(g,'Nickel',X,.193,1.75,.096,.024,3.46)
  if i==9 and g==L:box(g,'Ink',x,.24,2.32,w,.24,.126)
  if 2<=i<=8:
   rise=.49+.055*(i-2) if g==R else 0
   box(g,'Ink',x,.08,rise,w,.95,1.16)
   for k in range(6 if web else 8):
    d=1.12/(6 if web else 8)
    box(g,'Basalt',x,-.431,rise-.56+(k+.5)*d,w-.02,.075,d-.032)
    if k in (0,3,7):box(g,'Titanium',x,-.474,rise-.56+k*d+.034,w-.03,.029,.022)
   box(g,'Ink',x,-.085,rise-.58,w,.816,.062)
   box(g,'Nickel',x,-.472,rise+.578,w-.01,.072,.023)
   if j in [0,2] or i>=7:
    for X in ([-9.47,-7.05,-4.63] if j==1 else [x]):
     if not web:
      for p in [-.51,.51]:
       box(g,'Nickel',X+p,-.49,rise,.021,.035,.975)
       for q in [-.45,.45]:rod(g,'Nickel',(X+p,-.49,q+rise),(X+p,-.534,q+rise),.024)
     leaf(X,-.55,rise,1.01,.93)
   elif j==1:
    for X in [x-2.4,x,x+2.4]:
     for Z in [-.29,.27]:box(g,'Nickel',X,-.487,Z,1.36,.025,.024)
  elif i==9:
   box(g,'Ink',x,.52,.69,w,.13,.085)
   box(g,'Basalt',x,.378,-.096,w,.157,.263)
   box(g,'Nickel',x,.287,.032,w,.055,.021)
 pane(C,.47,7.43,.39,0,3.5,4)
 box(C,'Cement',3.95,.865,-.12,6.92,.895,.235)
 box(C,'Ink',3.95,.495,-.08,6.94,.129,.236)
 for x in [-.25,7.43]:
  pane(C,x,x+.72,1.06,0,3.5,1)
  pane(C,.39,1.06,x+.72 if x<0 else x,0,3.5,1,True)
 for sign in [-1,1]:
  X=13.85*sign
  for a,b,n in [(.69,4,3),(9,10.7,1),(15,16.2,1)]:
   pane(F,a,b,X,0,3.5,n,True)
   box(F,'Basalt',X,(a+b)/2,0,.33,b-a,.65 if a>5 else .26)
  for a,b in [(4,9),(10.7,15),(16.2,19)]:
   for y in seq(a,b,round((b-a)/1.45))[:-1]:
    d=(b-a)/round((b-a)/1.45)
    box(F,'Titanium',X,y+d/2,1.75,.32,d-.032,3.475)
    box(F,'Ink',X,y,1.75,.296,.051,3.498)
    if i%3==1:box(F,'Ink',X,y+d/2,.012,.326,d-.025,.022)
 for x in range(-12,13,4):
  box(F,'Titanium',x-1.64,18.85,1.75,.72,.32,3.485)
  pane(F,x-1.28,x+2,18.85,0,3.5,2)
  box(F,'Basalt',x+.36,18.86,.13,3.28,.35,.93)
def roof():
 box('Roof','Cement',0,10,-.14,27.9,17.8,.28)
 for a,b in [(-13.75,-.25),(8.15,13.75)]:box('Roof','Cement',(a+b)/2,.775,-.14,b-a,.65,.28)
 posts(1.75,False);posts(4.05,True)
 for g,a,b,n in bays:
  x=(a+b)/2;w=b-a;h=1.75 if g==L else 4.05
  box(g,'Basalt',x,.25,h-.27,w,.62,.54)
  box(g,'Ink',x,.36,h-1.69,w,.23,2.3)
  if g==R:pane(g,a,b,.632,0,1.21,n)
  if n==2:
   for X in seq(a+.14,b-.14,11):
    box(g,'Titanium',X,.013,h-1.69,.064,.327,2.21)
    box(g,'Nickel',X,-.157,h-1.69,.039,.036,2.194)
  else:
   for X in ([-9.43,-7.05,-4.67] if g==L else [x]):leaf(X,-.05,h-1.72,1.39 if g==L else 1.85,1.94)
   box(g,'LED',x,.025,h-.625,w,.046,.047)
   for X in seq(a,b,3 if g==L else 1):box(g,'Basalt',X,.09,h-1.69,.12,.3,2.3)
 box(C,'Basalt',3.95,.77,.15,8.4,1.12,.6)
 for x,h in [(-.43,1.75),(8.33,4.05)]:
  box('Roof','Basalt',x,2.3,h/2,.35,3.25,h)
  if x>0:
   for y in seq(.94,3.7,17):box('Roof','Nickel',8.115,y,2.35,.11,.048,2.34)
 for sign,h in [(-1,1.75),(1,4.05)]:
  box('Roof','Basalt',sign*13.83,2.3,h/2,.35,3.25,h)
  box('Roof','Titanium',sign*13.83,11.45,.51,.34,15.1,1.02)
  box('Roof','Basalt',sign*(7.1 if sign<0 else 11.05),3.99,h/2,13.8 if sign<0 else 5.85,.25,h)
 leaf(-14.08,2.3,.39,1.25,1.7,True)
 box('Roof','Titanium',0,18.85,.51,27.45,.3,1.02)
 box('Roof','Cement',-4,12,1.26,7,5,2.52)
 box('Roof','Basalt',-4,12,2.55,7.28,5.3,.16)
 box('Roof','Ink',-2,9.46,1.05,1.03,.1,2.1)
 for x in [-10,3,6,9]:
  box('Roof','Titanium',x,11,.65,2,3,1.3)
  for y in [10.3,11.7]:
   rod('Roof','Ink',(x,y,1.3),(x,y,1.38),.58,24)
   for t in range(-4,5):box('Roof','Nickel',x,y+t*.11,1.39,1.05,.036,.04)








