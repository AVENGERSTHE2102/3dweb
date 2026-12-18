import bpy as b,sys,json,math,hashlib,time,os,random
from mathutils import Vector
from math import *
from pathlib import Path as P
base=P.cwd()
web=False
exec(P('../scripts/v2/geometry/components.py').read_text(encoding='utf-8-sig').split('def seq')[0])
def obj(name,m,c=None,parent=None):
 o=b.data.objects.new(name,m);s.collection.objects.link(o);o.parent=parent;return o
def material(k,col,r=.43,metal=0,e=0,tex=0):
 m=b.data.materials.new(k);m.use_nodes=True;mats[k]=m
 t=m.node_tree;new=t.nodes.new;link=t.links.new;p=t.nodes.get('Principled BSDF').inputs
 rgba=(*col,1);p['Base Color'].default_value=rgba;p['Roughness'].default_value=r;p['Metallic'].default_value=metal
 m.diffuse_color=rgba
 if e:p['Emission Color'].default_value=rgba;p['Emission Strength'].default_value=e
 if k=='Glass':p['Transmission Weight'].default_value=1;p['IOR'].default_value=1.48
 if tex:
  co=new('ShaderNodeTexCoord');v=new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1,18,2) if k=='Oak' else (1,1,1);link(co.outputs['Object'],v.inputs[0])
  n=new('ShaderNodeTexNoise');link(v.outputs[0],n.inputs[0]);n.inputs['Scale'].default_value=tex;n.inputs['Detail'].default_value=6
  ramp=new('ShaderNodeValToRGB');link(n.outputs[0],ramp.inputs[0]);z=ramp.color_ramp.elements
  z[0].position=.27;z[0].color=tuple(a*.55 for a in col)+(1,);z[1].position=.73;z[1].color=tuple(a*1.2 for a in col)+(1,)
  if k in ('Stone','Marble'):
   for pos,mul in [(.489,.85),(.5,.54),(.505,.65),(.516,1.12)]:
    z.new(pos).color=tuple(a*mul for a in col)+(1,)
  link(ramp.outputs[0],p['Base Color']);bump=new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0003;link(n.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p['Normal'])
def light(x,y,z,w,power,color=(1,.84,.69),target=None):
 l=b.data.lights.new('Softbox','AREA');l.specular_factor=0;l.energy=power;l.shape='RECTANGLE';l.size=w;l.size_y=.116;l.color=color;o=obj('Light',l);o.visible_glossy=False;o.location=x,y,z
 if target:o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def prism(g,k,pts,z,h):
 n=len(pts);p=list(pts)
 if sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))<0:p.reverse()
 part(g,k,[(x,y,a) for a in [z,z+h] for x,y in p],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def seat(x,y,a):
 def at(u,v,z):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z
 rod(F,'Ink',(x,y,.07),(x,y,.41),.036,12)
 for i in range(5):
  q=i*2*pi/5;u,v=.265*cos(q),.265*sin(q)
  rod(F,'Ink',(x,y,.13),at(u,v,.065),.018);rod(F,'Ink',at(u-.022,v,.042),at(u+.022,v,.042),.039,10)
 box(F,'Linen',x,y,.456,.465,.44,.105,.046,a)
 for i in range(-8,9):
  t=i*.072
  rod(F,'Linen',at(.385*sin(t),-.38*cos(t)+.155,.454),at(.405*sin(t),-.405*cos(t)+.139,.9-.045*abs(t)),.032,10)
 for u in [-.216,.216]:
  rod(F,'Ink',at(u,0,.45),at(u,0,.65),.014);box(F,'Ink',*at(u,0,.65),.044,.24,.032,.01,a)
def plant(x,y):
 rod(F,'Stone',(x,y,0),(x,y,.4),.146,24,.19)
 for i in range(32):
  a=i*2.4;d=random.uniform(.18,.42);h=random.uniform(.68,1.43)
  def pt(r,u,z):return x+r*cos(a)-u*sin(a),y+r*sin(a)+u*cos(a),z
  rod(F,'Green',(x,y,.36),pt(d*.45,0,h-.13),.005)
  part(F,'Green',[pt(.45*d,0,h-.13),pt(.73*d,.065,h),pt(d,0,h-.06),pt(.73*d,-.065,h),pt(.75*d,0,h-.034)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
def furnish(k,x,y,w,h,arg=''):
 X=x+w/2;Y=y-h/2
 if k=='column':box('Core','Graphite',X,Y,1.5,w,h,3)
 if k in ('Stair','RearStair'):
  for i in range(10):
   for j in range(2):box('Core','Stone',x+w*(.26+.48*j),y-h*(.24+.074*i),.07+.14*(i if j else 19-i),w*.46,h*.074,.14)
  box('Core','Stone',X,y-h*.1,1.39,w,.2*h,.16)
  rod('Core','Nickel',(X,y-.22*h,.91),(X,y-.96*h,2.22),.033)
 if k=='Parking':
  for a in [.08,.92]:
   for t in [.04,.41,.59,.96]:box('Core','Nickel',x+w*a,y-h*t,1.48,.15,.15,2.96)
  for t in [.11,.315,.685,.89]:
   box('Core','Graphite',X,y-h*t,.09,w*.88,h*.18,.18)
   for a in [-.068,.068]:box('Core','Nickel',X,y-h*(t+a),.2,w*.88,.08,.08)
 if k=='plant':plant(X,Y)
 if k=='counter':
  box(F,'Ink',X,Y,.49,w-.09,h-.08,.86)
  for i in range(26):box(F,'Graphite',x+w-.04,y-.06-i*.073,.51,.08,.039,.89)
  for i in range(8):box(F,'Graphite',x+.06+i*.073,y-h+.04,.51,.038,.08,.89)
  box(F,'Glow',X,Y,.047,w-.1,h-.1,.035)
  part(F,'Graphite',[(x,y-h,1.08),(x+w+.12,y-h,1.08),(x+w+.12,y,1.08),(x,y,1.08),(x+.04,y-h+.24,.91),(x+w,y-h+.51,.23),(x+w,y-.35,.49),(x+.04,y-.2,.91)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],.007)
  seat(x-.4,Y,-pi/2);light(X+.36,Y,.085,.4,7,(1,.58,.23))
 if k=='wc':
  box(F,'White',X,y-.12,.51,.38,.21,1)
  rod(F,'White',(X,y-.42,.01),(X,y-.42,.43),.15,24,.213);rod(F,'Stone',(X,y-.42,.43),(X,y-.42,.445),.13,24)
  box(F,'White',x+.16,y-h+.22,.78,.31,.39,.18,.06)
  rod(F,'Nickel',(x+.07,y-h+.22,.84),(x+.07,y-h+.22,1),.018)
 if k=='sofa':
  box(F,'Linen',X,Y,.27,w,h,.43,.08);box(F,'Linen',X if w>h else x+.08,y-h+.08 if w>h else Y,.59,w if w>h else .15,.15 if w>h else h,.49,.064)
 if k=='shelf':
  box(F,'Oak',X,Y,.37,w,h,.74)
  for i in range(1,4):box(F,'Ink',X,y-h-.003,i*.18,w,.007,.006)
 if k in ('desk','meeting'):
  box(F,'Oak',X,Y,.746,w,h,.048,.016)
  for u in [x+.07,x+w-.07]:
   for v in [y-.07,y-h+.07]:rod(F,'Ink',(u,v,0),(u,v,.725),.024)
  if k=='meeting':
   box(F,'Rug',X,Y,.009,w+1.35,h+1.26,.018)
   for i in range(arg):
    for side in [-1,1]:
     if h>w:seat(X+side*(.31+w/2),y-h*(i+.5)/arg,side*pi/2)
     else:seat(x+w*(i+.5)/arg,Y+side*(.31+h/2),pi if side>0 else 0)
   if w>h:seat(x-.3,Y,-pi/2);seat(x+w+.3,Y,pi/2)
   else:seat(X,y+.29,pi);seat(X,y-h-.29,0)
   for j in [-.24,.24]:rod(F,'Ink',(X,Y+j,2.36),(X,Y+j,2.96),.006)
   box(F,'Ink',X,Y,2.34,.057,h,.069);box(F,'Glow',X,Y,2.30,.046,h,.015)
  else:
   a={'U':pi,'D':0,'L':-pi/2,'R':pi/2}[arg[0]];n=int(arg[1])
   for i in range(n):
    u=x+w*(i+.5)/n if w>h else X;v=y-h*(i+.5)/n if h>w else Y
    def point(d):return u+d*sin(a),v-d*cos(a)
    seat(*point(min(w,h)/2+.276),a)
    if n>1 or w+h>1.7:
     box(F,'Nickel',*point(-.084),.86,.065,.053,.19,.005,a)
     box(F,'Ink',*point(-.08),1.095,.493,.039,.294,.009,a)
     box(F,'Screen',*point(-.058),1.095,.468,.008,.265,.002,a)
     mu,mv=point(.132);rod(F,'Ink',(mu+.215*cos(a),mv+.215*sin(a),.776),(mu+.215*cos(a),mv+.215*sin(a),.808),.034,12,.028)
     box(F,'Graphite',*point(.142),.785,.344,.124,.021,.006,a)
     for j in range(4):box(F,'Ink',*point(.1+j*.027),.799,.32,.02,.006,.001,a)

def logo():
 import re
 src=P('../2west-logo-smooth.svg').read_text()
 f=base/'temp/mark.svg';f.write_text(re.sub('<rect[^>]+>','',src))
 b.ops.import_curve.svg(filepath=str(f))
 for idx,o in enumerate(list(s.objects)):
  if o.type!='CURVE':continue
  o.name='72 West';o.rotation_euler=(pi/2,0,pi/2);o.scale=(6,6,6);o.location=(.033+.004*idx,-5.42,1.68);o.data.extrude=.0018;o.data.resolution_u=3
  m=o.data.materials[0];c=m.diffuse_color[:];m=b.data.materials.new("Enamel");o.data.materials[0]=m;m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF').inputs;p['Base Color'].default_value=c;p['Emission Color'].default_value=c;p['Emission Strength'].default_value=.65
  o.parent=parent
  b.context.view_layer.objects.active=o;o.select_set(True);b.ops.object.convert(target='MESH');o.select_set(False)
def build(name):
 global s,mats,parent,fc,groups,F,cache,web,cam,scale,d,root,flat,lo
 web=False;cache={};random.seed(72)
 b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
 b.context.preferences.filepaths.save_version=0;s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True;s.cycles.max_bounces=7;s.cycles.transmission_bounces=6
 prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
 for dv in prefs.devices:dv.use=dv.type=='OPTIX'
 if any(q.use for q in prefs.devices):s.cycles.device='GPU'
 print('DEVICE',s.cycles.device,flush=True)
 s.world=b.data.worlds.new('Daylight');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.73,.83,1,1);bg.inputs[1].default_value=2.1
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 mats={}
 for k,args in dict(Oak=((.47,.28,.146),.39,0,0,3),Linen=((.332,.285,.248),.81,0,0,145),Rug=((.112,.136,.152),.88,0,0,22),Green=((.071,.19,.043),),White=((.79,.78,.742),),Marble=((.3,.32,.36),.23,0,0,.47),Stone=((.19,.21,.24),.145,0,0,.45),Ink=((.023,.026,.031),.31,.41),Graphite=((.079,.085,.1),.36,.28),Nickel=((.46,.46,.45),.27,.85),Glass=((.939,.98,1),.041),Glow=((1,.71,.42),.31,0,9),LED=((1,.94,.82),.3,0,6),Screen=((.045,.115,.175),.24,0,.46),Ash=((.62,.51,.4),.45,0,0,5)).items():material(k,*args)
 d=json.loads(P('specifications/'+name+'.json').read_text());scale=d['pixelsPerMeter'];lo=name=='lobby';flat='floor' in name
 root=obj(name,None);fc=None;F='ProposedFurniture' if name.startswith('proposed') else 'Furniture'
 groups={k:s.collection for k in ['Doors','Slab','External','Partitions','Ceiling',F,'Core']}
 H=3.25 if lo else 3
 def xy(x,y):return x/scale,-y/scale
 def run(a,bv,g,k,z,t,h):
  x,y=xy(*a);u,v=xy(*bv);box(g,k,(x+u)/2,(y+v)/2,z,hypot(u-x,v-y),t,h,.004,atan2(v-y,u-x))
 def wall(a,bv,typ):
  vert=a[0]==bv[0];i=int(vert);j=1-i;l,r=sorted([a[i],bv[i]]);c=a[j]
  def at(t):return [c,t] if vert else [t,c]
  def on(seg,t):return seg[j]==seg[j+2]==c and min(seg[i],seg[i+2])<=t<=max(seg[i],seg[i+2])
  shared=[]
  if flat and typ==0:
   for other,points in d['rooms'].items():
    if other==key:continue
    for aa,bb in zip(points,points[1:]+points[:1]):
     if aa[j]==bb[j]==c:shared.append(aa+bb)
  lines=d['windows']+d['doors']+shared;ticks=sorted({l,r}|{v for seg in lines if seg[j]==seg[j+2]==c for v in [seg[i],seg[i+2]] if l<v<r})
  for start,end in zip(ticks,ticks[1:]):
   mid=(start+end)/2;door=any(on(seg,mid) for seg in d['doors']);win=any(on(seg,mid) for seg in d['windows'])
   g='Doors' if door else 'External' if typ==0 and not any(on(seg,mid) for seg in shared) else 'Partitions'
   if shared and typ==0 and a[i]>bv[i] and any(on(seg,mid) for seg in shared):continue
   def stripe(k,z,t,h):run(at(start),at(end),g,k,z,t,h)
   if door or win or typ==2:
    stripe('Glass' if typ!=1 else 'Oak',H/2,.014 if typ!=1 else .048,H)
    for t in [start,end]:
     x,y=xy(*at(t));box(g,'Ink',x,y,H/2,.044,.044,H)
    for z in [.042,H-.042,2.33]:stripe('Ink',z,.072,.063)
    if door:
     x,y=xy(*at(start+.8*(end-start)));rod(g,'Nickel',(x+.05*vert,y-.05*(not vert),.84),(x+.05*vert,y-.05*(not vert),1.36),.018)
    if win and not door:
     for m in range(1,ceil((end-start)/scale/1.48)):
      x,y=xy(*at(start+m*(end-start)/ceil((end-start)/scale/1.48)));box(g,'Ink',x,y,H/2,.058,.072,H)
   else:
    stripe('Marble' if lo else 'White',H/2,.15 if not lo else .046,H);stripe('Nickel' if lo else 'Graphite',.046,.16 if not lo else .055,.092)
    if lo:
     for z in [.59,1.72,2.86]:stripe('Ink',z,.048,.005)
     for t in range(start+94,end,94):
      x,y=xy(*at(t));box(g,'Ink',x,y,H/2,.049 if vert else .004,.004 if vert else .049,H)
 for key,poly in d['rooms'].items():
  parent=obj(key,None,parent=root);pts=[xy(*a) for a in poly]
  prism('Slab','Stone' if lo or flat else 'Ash',pts,-.17,.17);prism('Ceiling','White',pts,H,.13)
  for a,v in zip(poly,poly[1:]+poly[:1]):wall(a,v,0)
  for q in d['partitions']:
   if len(q)>5 and q[5]!=key:continue
   wall(q[:2],q[2:4],1 if len(q)>4 else 2)
  for k,x,y,w,h,*args in d['items']:
   if args and args[-1] in d['rooms']:
    if args.pop()!=key:continue
   furnish(k,*xy(x,y),w/scale,h/scale,*args)
  if lo:
   logo()
   for x,ys in [(.058,[-3.93,-.65]),(3.59,[-5.92,-2.22])]:
    for y in ys:
     box('External','Ink',x,y+.41,H/2,.07,.84,H)
     for i in range(17):box('External','Graphite',x+(.052 if x<1 else -.052),y+i*.051,H/2,.061,.026,H)
   for y in [-1.325,-2.675]:
    box('Core','Nickel',.043,y,1.18,.075,1.09,2.36);box('Core','Ink',.084,y,1.18,.01,.012,2.36)
   for x in [.14,3.51]:box('Ceiling','Glow',x,-3.68,3.13,.032,7.3,.045)
   box('Ceiling','White',1.825,-3.75,3.163,3.28,7.11,.116)
   for i in range(6):
    for x in [1,2.65]:
     y=-.84-i*1.08;rod('Ceiling','Ink',(x,y,3.08),(x,y,3.114),.083,24);rod('Ceiling','LED',(x,y,3.075),(x,y,3.08),.061,24)
     light(x,y,3.02,.29,17)
   for i in range(1,7):box('Slab','Graphite',1.825,-1.2*i,.001,3.65,.003,.002)
   for x in [1.21,2.42]:box('Slab','Graphite',x,-3.67,.001,.003,7.34,.002)
   light(1.75,-7.14,2.45,3,127,(.82,.91,1),(1,-4,1.1))
  elif not flat:
   def intersect_point_poly_2d(q,p):return sum((a.y>q.y)!=(v.y>q.y) and a.x>q.x for a,v in zip(p,p[1:]+p[:1]))%2
   for x in range(ceil(min(p[0] for p in pts)),ceil(max(p[0] for p in pts)),2):
    for y in range(ceil(min(p[1] for p in pts)),ceil(max(p[1] for p in pts)),2):
     if all(intersect_point_poly_2d(Vector((x+t,y)),[Vector(p) for p in pts]) for t in [-.68,.68]):
      box('Ceiling','Ink',x,y,2.985,1.34,.154,.036);box('Ceiling','LED',x,y,2.961,1.29,.117,.014);light(x,y,2.91,1.25,83,(1,.91,.79))
   for i in range(1,70):
    for j in range(1,45):
     x=i*.6;y=-j*.6
     if all(intersect_point_poly_2d(Vector((x+t,y+u)),[Vector(p) for p in pts]) for t in [-.298,.298] for u in [-.298,.298]):
      box('Ceiling','White',x,y,2.992,.594,.594,.016,.002)
      box('Slab','Ash',x,y,.002,.597,.597,.004,.001)
  if name=='office-02':
   for i in range(3):
    xx=253/scale-.086;yy=-250/scale+(i-1)*.51
    box(F,'Ink',xx,yy,1.68,.03,.476,.83)
    box(F,'White',xx-.02,yy,1.68,.015,.45,.8)
    for j,k in enumerate(['Rug','Oak','Graphite']):
     rod(F,k,(xx-.03-j*.004,yy,1.84-.16*j),(xx-.034-j*.004,yy,1.84-.16*j),.151-.022*((i+j)%3),36)
  flush()
 cam=obj('Tour',b.data.cameras.new('Tour'));s.camera=cam
def aim(a,v,l):
 cam.location=a;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(Vector(v)-Vector(a)).to_track_quat('-Z','Y');cam.data.lens=l
def view():
 if lo:aim((2.62,-7.28,1.46),(1.32,-3,.85),15.3)
 elif d['name']=='office-01':aim((229/scale,-119/scale,1.47),(317/scale,-102/scale,1.27),18)
 else:
  q=[(x/scale,-y/scale,1.55) for x,y in d['route']];aim(q[2] if len(q)>4 else q[1],q[-1],20)
def render(n,w):
 s.render.resolution_x=w;s.render.resolution_y=round(w*.66);s.render.resolution_percentage=100;s.render.filepath=str(base/'renders'/(n+'.png'));b.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:]
if args[0].startswith('pass'):
 for n in args[1:]:build(n);view();render(n+args[0],640)

def hide(*names):
 for o in s.objects:
  if o.type=='MESH':o.hide_render=any(' '+k+' ' in o.name for k in names)
def paths(n):
 pts=[Vector((x/scale,-y/scale,0)) for p in d['rooms'].values() for x,y in p]
 x,y=[(max(p[i] for p in pts)+min(p[i] for p in pts))/2 for i in (0,1)]
 radius=max((p-Vector((x,y,0))).length for p in pts)
 v=Vector((x,y,.76));dist=radius*2.85
 iso=v+Vector((.44,-.69,.74))*dist
 top=v+Vector((0,-.001,dist*1.1))
 keys=[];checks=[];last=None
 def key(label,a,t,l,hideList,cut=False):
  nonlocal last
  a=Vector(a);t=Vector(t);aim(a,t,l);q=cam.rotation_quaternion
  frame=1+len(keys)*58
  for prop in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=prop,frame=frame)
  cam.data.keyframe_insert(data_path='lens',frame=frame)
  def conv(p):return [p.x,p.z,-p.y]
  keys.append(dict(label=label,frame=frame,position=conv(a),target=conv(t),quaternion=[(q.x-q.w)/sqrt(2),(q.y+q.z)/sqrt(2),(q.z-q.y)/sqrt(2),(q.w+q.x)/sqrt(2)],verticalFOV=degrees(2*atan(36*.66/(2*l))),hide=hideList,cut=cut))
  if last is not None and not cut:
   vec=a-last
   for off in [Vector((0,0,z)) for z in [0,-.67,-1.17]]:
    for o in s.objects:
     if o.type!='MESH' or any(' '+k+' ' in o.name for k in hideList):continue
     if vec.length and o.ray_cast(last+off,vec.normalized(),distance=vec.length)[0]:checks.append([label,o.name,off.z]);keys[-1]['cut']=True
  last=a
 b.context.view_layer.update()
 key('Overview',top,v,30,['Ceiling'])
 key('Dollhouse',iso,v,30,['Ceiling'])
 key('Cutaway',v+(top-v)*.82+(iso-v)*.18 if lo else iso*.83+v*.17,v,27,['Ceiling','Doors'] if lo else ['Ceiling','External','Doors'])
 for k,p in d['rooms'].items():
  if k.startswith('Office') or k=='Suite':
   center=Vector((sum(i for i,j in p)/len(p)/scale,-sum(j for i,j in p)/len(p)/scale,.6))
   key(k,center+(iso-v)*(.41 if flat else .78),center,26,['Ceiling','External','Doors'],True)
 q=[Vector((i/scale,-j/scale,1.56)) for i,j in d['route']]
 for i,a in enumerate(q):
  t=q[i+1] if i<len(q)-1 else a+(a-q[i-1])
  key(('Entrance' if not i else 'Reception' if i==1 else 'Lift' if lo or flat else 'Workstations')+str(i),a,t,21,['Doors'],i==0)
 for kind,label in [('meeting','Meeting'),('desk','Cabin')]:
  items=[z for z in d['items'] if z[0]==kind]
  if items and not flat:
   _,u,w,h,j,*_=items[0 if n in ('office-01','office-02') else 2 if n=='office-04' and kind=='desk' else -1];t=Vector(((u+h/2)/scale,-(w+j/2)/scale,1.12))
   key(label,min(q,key=lambda a:(a-t).length),t,26,['Doors'],True)
 view();key('Enquiry',cam.location.copy() if not flat else iso,v if flat else Vector(cam.location)+cam.rotation_quaternion@Vector((0,0,-3)),30 if flat else cam.data.lens,['Ceiling'] if flat else [],True)
 for i,k in enumerate(keys):k['t']=i/(len(keys)-1)
 s.frame_end=keys[-1]['frame']
 P('cameras/'+n+'.json').write_text(json.dumps(dict(keys=keys,rayHits=checks,up='Y',aspect=1/.66),indent=1))
 return keys
def export(n):
 for o in s.objects:o.select_set(o.type in ['EMPTY','MESH'])
 for m in mats.values():
  p=m.node_tree.nodes.get('Principled BSDF').inputs
  for port in ['Base Color','Normal']:
   for link in list(p[port].links):m.node_tree.links.remove(link)
  if m.name=='Glass':
   p['Transmission Weight'].default_value=0;p['Alpha'].default_value=.17;m.surface_render_method='BLENDED'
 path=base/'exports'/(n+'.glb')
 b.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_apply=False,export_yup=True,export_cameras=False)
 expected=set(d['rooms']);b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=str(path))
 meshes=list(b.data.meshes)
 result=dict(bytes=path.stat().st_size,triangles=sum(len(o.data.loop_triangles) for o in b.context.scene.objects if o.type=='MESH'),meshes=len(meshes),textureBytes=sum(i.size[0]*i.size[1]*4 for i in b.data.images),missingRoots=sorted(expected-set(b.data.objects.keys())),invalid=[m.name for m in meshes if m.validate()],materials=len(b.data.materials))
 P('reports/'+n+'.json').write_text(json.dumps(result))
def produce(n):
 build(n);keys=paths(n)
 s.cycles.samples=20;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.04
 def shot(i,suffix,w):
  k=keys[i];hide(*k['hide']);s.frame_set(k['frame']);render(n+suffix,w)
 if args[0]=='review':
  s.cycles.samples=5
  shot(1,'-iso-preview',560)
  if not flat:shot(-1,'-review',560)
  return
 s.frame_set(keys[1 if flat else -1]['frame']);hide(*(['Ceiling'] if flat else []))
 s.render.resolution_x=2048;s.render.resolution_y=1352
 if n=='office-03':
  b.data.libraries.write(str(base/'materials/finishes.blend'),set(mats.values()),fake_user=True)
  b.data.libraries.write(str(base/'furniture-library/studio.blend'),{o for o in s.objects if ' Furniture ' in o.name},fake_user=True)
 b.ops.wm.save_as_mainfile(filepath=str(base/'blender'/(n+'.blend')))
 if args[0]!='models':
  if not flat:shot(-1,'-interior',2048)
  shot(1,'-iso',2048);shot(2,'-cutaway',1280)
 hide();export(n)
if args[0] in ['review','models','final']:
 for n in args[1:]:produce(n)
if args[0] in ('plates','refresh','recut'):
 for n in args[1:]:
  b.ops.wm.open_mainfile(filepath=str(base/'blender'/(n+'.blend')))
  s=b.context.scene;keys=json.loads(P('cameras/'+n+'.json').read_text())['keys']
  prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
  for dev in prefs.devices:dev.use=dev.type=='OPTIX'
  for i,suffix,w in [(-1,'interior',2048),(1,'iso',2048),(2,'cutaway',1280)]:
   if args[0]=='recut' and i!=2:continue
   if i==-1 and 'floor' in n:continue
   name=n+'-'+suffix
   if args[0]=='plates' and (base/'renders'/(name+'.png')).exists():continue
   k=keys[i];hide(*k['hide']);s.frame_set(k['frame']);s.cycles.samples=20 if i==-1 else 8;render(name,w)
if args[0]=='verify':
 import struct
 for n in args[1:]:
  b.ops.wm.read_factory_settings(use_empty=True)
  path=base/'exports'/(n+'.glb');data=path.read_bytes()
  g=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
  b.ops.import_scene.gltf(filepath=str(path))
  meshes=list(b.data.meshes);objects=b.context.scene.objects
  expected=set(json.loads(P('specifications/'+n+'.json').read_text())['rooms'])
  images=[i for i in b.data.images if i.type=='IMAGE']
  k=json.loads(P('cameras/'+n+'.json').read_text())
  result=dict(bytes=len(data),masterBytes=P('blender/'+n+'.blend').stat().st_size,triangles=sum(len(o.data.loop_triangles) for o in objects if o.type=='MESH'),vertices=sum(len(o.data.vertices) for o in objects if o.type=='MESH'),meshes=len(meshes),textureBytes=sum(i.size[0]*i.size[1]*4 for i in images),textures=len(images),missingRoots=sorted(expected-set(objects.keys())),invalid=[m.name for m in meshes if m.validate()],materials=len(b.data.materials),noUV=[m.name for m in meshes if not m.uv_layers],keys=len(k['keys']),rayHits=k['rayHits'])
  assert not result['invalid'] and not result['missingRoots'] and result['textures']==len(g['images']) and all(i.size[0] for i in images),result
  P('reports/'+n+'.json').write_text(json.dumps(result,indent=1))
