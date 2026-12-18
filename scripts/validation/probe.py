import bpy as b,platform,shutil,ctypes,os,json,time
m=(ctypes.c_uint64*8)();m[0]=64;ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
r=dict(version=b.app.version_string,cpu=platform.processor(),threads=os.cpu_count(),RAM=m[1],storage=shutil.disk_usage('.'))
s=b.context.scene
r['image']=list(b.data.images.load(os.path.abspath('references/front-reference.webp')).size)
t=b.data.images.new('probe',64,64);t.filepath_raw=os.path.abspath('temp/test.png');t.file_format='PNG';t.save()
p=b.context.preferences.addons['cycles'].preferences
s.render.resolution_x=s.render.resolution_y=64;s.render.resolution_percentage=100;s.cycles.samples=2;s.cycles.use_denoising=False
for k in ['OPTIX','CUDA','EEVEE']:
 try:
  start=time.time()
  if k!='EEVEE':
   s.render.engine='CYCLES';p.compute_device_type=k;p.refresh_devices()
   for d in p.devices:d.use=d.type==k
   r[k]=[d.name for d in p.devices if d.use];assert r[k];s.cycles.device='GPU'
  else:s.render.engine='BLENDER_EEVEE'
  s.render.filepath=os.path.abspath('temp/'+k+'.png');b.ops.render.render(write_still=True);r[k+'Seconds']=time.time()-start
 except Exception as e:r[k+'Error']=repr(e)
 json.dump(r,open('reports/hardware.json','w'),indent=2)
f=os.path.abspath('temp/test.glb');b.ops.export_scene.gltf(filepath=f);b.ops.wm.read_factory_settings(use_empty=True);b.ops.import_scene.gltf(filepath=f);r['roundtrip']=len(b.data.meshes);json.dump(r,open('reports/hardware.json','w'),indent=2)
