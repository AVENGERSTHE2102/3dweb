import bpy as b,sys,os,math,random,json,time,hashlib
from math import sin,cos,pi,sqrt
from mathutils import Vector
from pathlib import Path
start=time.time()
base=Path.cwd()
def module(p):exec(compile((base/'scripts/v2'/(p+'.py')).read_text(encoding='utf-8-sig'),p,'exec'),globals())
web='web' in sys.argv
args=sys.argv[sys.argv.index('--')+1:];stage=args[0];final=stage=='final'
mode='web' if web else 'master'
spec=json.load(open('specifications/building-spec.json',encoding='utf-8-sig'))['metres']
random.seed(72)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
b.context.preferences.filepaths.save_version=0
def coll(name,parent=s.collection):
 c=b.data.collections.new(name);parent.children.link(c);return c
root=coll('72West');building=coll('Building',root);floors=coll('Floors',building)
groups={n:coll(n,building) for n in 'Structure GroundFloor LeftWing CentralCurtainWall RightWing Facade DecorativeEmblems Roof Interior'.split()}
env=coll('Environment',root);cams=coll('Cameras',root);controls=coll('AnimationControls',root);refs=coll('ReferenceImages',root)
def obj(name,data,c,pos=(0,0,0),parent=None):
 o=b.data.objects.new(name,data);c.objects.link(o);o.parent=parent;o.location=pos;return o
module('materials/library')
module('materials/finish')
module('geometry/components')
module('facade/envelope')
module('interiors/fitout')
if not web:module('interiors/garden')
module('interiors/detail')
plant=pot
for level in range(10):
 z0=0 if not level else spec['ground']+(level-1)*spec['pitch']
 name='Floor_%02d'%level
 fc=coll(name,floors);parent=obj(name,None,fc,(0,0,z0))
 parent['datum_m']=z0
 if level:office_shell(level);office(level);floor_detail(level)
 else:store();hotel()
 flush()
z0=37.7;parent=obj('Roof assembly',None,groups['Roof'],(0,0,z0));fc=None
roof();flush()
if not web:
 parent=None;z0=0;landscape();flush()
 for i in ['front','perspective']:
  ref=obj('Reference '+i,None,refs);ref.empty_display_type='IMAGE';ref.data=b.data.images.load(str(base/'references'/(i+'-reference.webp')));ref.rotation_euler.x=pi/2;ref.empty_display_size=47.5;ref.location=(0,21,19.5)
 refs.hide_viewport=True;refs.hide_render=True
if not web:module('lighting/sky')
else:module('lighting/websky')
module('lighting/studio')
module('cameras/rig')
b.context.view_layer.update()
if final or web:b.ops.file.pack_all()
out=str(base/'blender'/(('72west-'+mode+'-v2.blend')))
if final or web:b.ops.wm.save_as_mainfile(filepath=out,compress=True)
def stats():
 ms=[o.data for o in s.objects if o.type=='MESH']
 return dict(seconds=time.time()-start,bytes=os.stat(out).st_size,objects=len(s.objects),meshObjects=len(ms),uniqueMeshes=len(set(ms)),vertices=sum(len(m.vertices) for m in ms),triangles=sum(len(m.loop_triangles) for m in ms),materials=len(b.data.materials),images=len(images),RGBA8bytes=sum(i.size[0]*i.size[1]*4 for i in images.values()))
if final:json.dump(stats(),open('reports/master-v2.json','w'),indent=2)
if web:
 json.dump(stats(),open('reports/web-v2.json','w'),indent=2)
 module('web')
else:module('render')







