import bpy as b,time,sys,json
from pathlib import Path
base=Path.cwd()
b.ops.wm.open_mainfile(filepath=str(base/'blender/72west-master.blend'))
s=b.context.scene
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
day=b.data.collections['Lighting_Day'];night=b.data.collections['Lighting_Night']
def mood(dark):
 s.world=b.data.worlds['After sunset' if dark else 'Coastal daylight']
 day.hide_render=dark;night.hide_render=not dark
 day.hide_viewport=dark;night.hide_viewport=not dark
 s.view_settings.exposure=-.24 if dark else -.55
def render(name,view,dark=False,height=760,samples=6,ratio=.914,folder='previews'):
 mood(dark);s.camera=b.data.objects[view];s.render.resolution_y=height;s.render.resolution_x=round(height*ratio);s.cycles.samples=samples
 s.render.filepath=str(base/'renders'/folder/(name+'.png'));t=time.time();b.ops.render.render(write_still=True)
 with open('reports/timings.csv','a') as f:print(name,height,samples,round(time.time()-t,2),sep=',',file=f)
if 'preview' in sys.argv:
 render('perspective','perspective',True)
 render('front','front',False,760,6,.841)
 chalk=b.data.materials.new('Chalk');chalk.diffuse_color=(.29,.29,.29,1);b.context.view_layer.material_override=chalk
 render('clay','perspective')
 b.context.view_layer.material_override=None
if 'final' in sys.argv:
 render('elevation','front',False,1550,16,.841,'final')
 render('night','perspective',True,2048,32,.914,'final')
 render('day','perspective',False,2048,32,.914,'final')
 render('entrance','entrance',True,1000,24,1.6,'final')
 render('facade','facade',False,1280,20,.94,'final')
if 'inspect' in sys.argv or 'spread' in sys.argv:
 s.frame_set(689)
 render('exploded','Dolly',False,960,8,.87)
 s.frame_set(1)
if 'inspect' in sys.argv:
 for v in ['rear','left','right','rooftop','elevated']:render(v,v,False,620,5,1)
 w=b.data.materials.new('Topology');w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links.new
 wire=n.new('ShaderNodeWireframe');wire.use_pixel_size=True;wire.inputs[0].default_value=.65
 mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.86,.88,.93,1);mix.inputs[2].default_value=(.005,.016,.033,1);l(wire.outputs[0],mix.inputs[0])
 em=n.new('ShaderNodeEmission');l(mix.outputs[0],em.inputs[0]);l(em.outputs[0],n.get('Material Output').inputs[0])
 b.data.collections['Environment'].hide_render=True;b.context.view_layer.material_override=w
 render('wireframe','perspective',False,1500,5)



