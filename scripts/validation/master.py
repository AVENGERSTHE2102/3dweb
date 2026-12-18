import bpy as b,json,os
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
b.ops.wm.open_mainfile(filepath=os.path.abspath('blender/72west-master.blend'))
s=b.context.scene
spec=json.load(open('specifications/building-spec.json',encoding='utf-8-sig'))['front']
def measure(name,width,items):
 c=b.data.objects[name];s.render.resolution_x=width;s.render.resolution_y=950
 result=[]
 for key,p,ref in items:
  q=world_to_camera_view(s,c,Vector(p));xy=(q.x*width,(1-q.y)*950)
  err=sum((a-v)**2 for a,v in zip(xy,ref))**.5
  result.append([key,ref,list(map(lambda x:round(x,2),xy)),round(err,2)])
 return dict(points=result,meanPixels=sum(x[-1] for x in result)/len(result))
leaves=sorted([tuple(o.matrix_world.translation) for o in b.data.collections['DecorativeEmblems'].objects if o.matrix_world.translation.z>35 and o.matrix_world.translation.y<.2])
front=[('crown L',(-14,-.09,39.45),(114,74)),('crown C',(.47,1.25,38.15),(400,100)),('crown R',(14,-.09,41.75),(674,28)),('base',(-14.95,-1.25,0),(100,863)),('canopy',(14.95,-1.25,6.2),(705,739))]
front+=[('crown leaf',p,v) for p,v in zip(leaves,spec['leaves'])]
front+=[('flank leaf',tuple(o.matrix_world.translation),(152,spec['bands'][int(o.parent.name[-2:])-2])) for o in b.data.collections['DecorativeEmblems'].objects if o.location.x<-11 and o.parent.name.startswith('Floor_')]
oblique=[('near',(-14,0,39.45),(253,35)),('left end',(-.25,0,39.45),(494,150)),('centre',(.47,1.25,38.15),(519,166)),('right start',(8.15,0,41.75),(657,124)),('right end',(14,0,41.75),(730,164)),('near plinth',(-14.95,-1.2,0),(265,885)),('far plinth',(14.95,-1.2,0),(751,870))]
result=dict(front=measure('front',799,front),perspective=measure('perspective',868,oblique),leaves=len(b.data.collections['DecorativeEmblems'].objects),packed=[i.name for i in b.data.images if i.packed_file],meshIssues=[],cameras=[o.name for o in s.objects if o.type=='CAMERA'])
dg=b.context.evaluated_depsgraph_get()
tv=tt=0
for o in s.objects:
 if o.type!='MESH':continue
 m=o.evaluated_get(dg).data;tv+=len(m.vertices);tt+=len(m.loop_triangles)
 if not o.data.uv_layers or not o.active_material:result['meshIssues'].append(o.name)
result.update(evaluatedVertices=tv,evaluatedTriangles=tt)
for frame in [1,689]:
 s.frame_set(frame)
 result[str(frame)]=[round(b.data.objects['Floor_%02d'%i].matrix_world.translation.z,3) for i in range(10)]
json.dump(result,open('reports/landmarks.json','w'),indent=2)
assert len(leaves)==4 and len(result['packed'])>=23 and not result['meshIssues'] and result['689'][-1]>47
