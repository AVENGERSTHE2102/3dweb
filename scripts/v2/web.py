import struct,numpy as np
path=base/'exports/72west-v2.glb'
for o in s.objects:o.select_set(o.type in ['MESH','EMPTY'])
b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_yup=True,export_texcoords=True,export_normals=True,export_extras=True,export_materials='EXPORT')
def audit():
 b.context.view_layer.update()
 ms=[o for o in s.objects if o.type=='MESH'];v=np.array([tuple(o.matrix_world@Vector(c)) for o in ms for c in o.bound_box])
 unique=set(o.data for o in ms)
 return dict(meshObjects=len(ms),triangles=sum(len(o.data.loop_triangles) for o in ms),bounds=[v.min(0).tolist(),v.max(0).tolist()],floors={o.name:[round(o.matrix_world.translation.z,4),len(o.children)] for o in s.objects if o.name.startswith('Floor_') and o.type=='EMPTY'},noUV=[m.name for m in unique if not m.uv_layers],badNormals=sum(p.normal.length<.98 for m in unique for p in m.polygons),badMesh=[m.name for m in unique if m.validate(clean_customdata=False)],noParent=[o.name for o in ms if not o.parent],materials=sorted(set(o.active_material.name for o in ms)),missingImages=[i.name for i in b.data.images if i.type=='IMAGE' and (not i.size[0] or not len(i.pixels))])
def snapshot(name):
 s.camera=b.data.objects['perspective'];s.render.resolution_x=695;s.render.resolution_y=760;s.cycles.samples=8
 s.render.filepath=str(base/'renders/v2'/(name+'.png'));b.ops.render.render(write_still=True)
with path.open('rb') as f:
 assert f.read(4)==b'glTF'
 ver,size,length=struct.unpack('<III',f.read(12));assert size==path.stat().st_size and ver==2
 assert f.read(4)==b'JSON';js=json.loads(f.read(length))
report=dict(bytes=size,primitives=sum(len(m['primitives']) for m in js['meshes']),embedded=all('bufferView' in i for i in js['images']),textureImages=len(js['images']),blend=[a['name'] for a in js['materials'] if a.get('alphaMode')=='BLEND'],before=audit())
snapshot('web-source')
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
b.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
report['after']=audit()
json.dump(report,open('reports/roundtrip-v2.json','w'),indent=2)
root=coll('Verification',s.collection);cams=coll('Cameras',root)
module('lighting/studio');module('cameras/rig')
snapshot('web-reimport')
report['decoded']={i.name:list(i.size) for i in b.data.images if i.type=='IMAGE'}
json.dump(report,open('reports/roundtrip-v2.json','w'),indent=2)


