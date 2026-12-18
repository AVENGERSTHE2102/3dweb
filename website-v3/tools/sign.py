import bpy as b, pathlib, math
base=pathlib.Path(__file__).resolve().parents[1]
s=b.context.scene
s.frame_set(465)
for o in s.objects:
 if o.type=='MESH':o.hide_render=o.name.startswith('72 West')
b.ops.mesh.primitive_plane_add(size=1,location=(.051,-5.007,2.218),rotation=(math.pi/2,0,math.pi/2))
o=b.context.object;o.scale=(.826,1.077,1)
m=b.data.materials.new('Authorized enamel');m.use_nodes=True;o.data.materials.append(m)
t=m.node_tree;im=t.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(base/'public/assets/enamel.png'))
p=t.nodes.get('Principled BSDF')
for a,c in [('Color','Base Color'),('Color','Emission Color'),('Alpha','Alpha')]:t.links.new(im.outputs[a],p.inputs[c])
p.inputs['Emission Strength'].default_value=.35
prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=18;s.cycles.use_denoising=True;s.render.resolution_x=1680;s.render.resolution_y=1108;s.render.resolution_percentage=100;s.render.filepath=str(base/'.tmp/signed.png');s.render.image_settings.file_format='PNG'
b.ops.render.render(write_still=True)
