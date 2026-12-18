day=coll('Lighting_Day',root);night=coll('Lighting_Night',root)
def light(c,name,pos,energy,color,size,target=None):
 data=b.data.lights.new(name,'SUN' if name=='Sun' else 'AREA')
 o=obj(name,data,c,pos);o.visible_transmission=False;o.visible_glossy=False;data.energy=energy;data.color=color
 if data.type=='SUN':data.angle=.083
 else:data.shape='DISK';data.size=size
 if target:o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 return o
def sky(key,low,high):
 w=b.data.worlds.new(key);w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links.new
 t=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB')
 t.location=(-950,0);sep.location=(-740,0);r.location=(-500,0)
 l(t.outputs['Normal'],sep.inputs[0]);ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';ab.location=(-570,-200);l(sep.outputs[2],ab.inputs[0]);l(ab.outputs[0],r.inputs[0]);l(r.outputs[0],n.get('Background').inputs[0])
 r.color_ramp.elements[0].color=(*low,1);r.color_ramp.elements[1].color=(*high,1);r.color_ramp.elements[1].position=.64
 cloud=n.new('ShaderNodeTexNoise');cloud.location=(-900,-460);cloud.inputs['Scale'].default_value=6;cloud.inputs['Detail'].default_value=6
 l(t.outputs['Normal'],cloud.inputs['Vector'])
 remap=n.new('ShaderNodeMapRange');remap.location=(-510,-450)
 for index,value in enumerate([.45,.72,0,.145 if key=='After sunset' else .22],1):remap.inputs[index].default_value=value
 l(cloud.outputs[0],remap.inputs[0])
 mix=n.new('ShaderNodeMixRGB');mix.location=(-185,-175);mix.inputs[2].default_value=(*low,1)
 l(remap.outputs[0],mix.inputs[0]);l(r.outputs[0],mix.inputs[1]);l(mix.outputs[0],n.get('Background').inputs[0])
 w.use_fake_user=True
 return w
wd=sky('Coastal daylight',(.82,1.27,2.19),(.105,.36,.98));wn=sky('After sunset',(.58,.43,.405),(.028,.066,.226))
light(day,'Sun',(-35,-47,46),3.2,(1,.85,.69),1,(0,0,0))
light(night,'Sky fill',(-9,-23,31),2400,(.52,.67,1),18,(0,4,16))
if not web:
 for i in range(10):
  z=4.58 if i==0 else 9.23+(i-1)*3.5
  for x in [-9,-3,3,10]:
   a=light(building,'3500K wash',(x,4,z),random.uniform(220,750) if i else 1180,(1,.473,.172),3.6)
   a.parent=b.data.objects['Floor_%02d'%i];a.location.z-=a.parent['datum_m']
 for x in [-12,-6,0,6,12]:light(night,'Entry',(x,-.64,4.61),155,(1,.64,.32),.67)
 for y in [5,8,12,14,17]:light(night,'Graze',(-14.32,y,6.37),290,(1,.54,.25),.32,(-14,y,11))
def mood(dark):
 s.world=wn if dark else wd;day.hide_render=dark;night.hide_render=not dark
 day.hide_viewport=dark;night.hide_viewport=not dark
 s.view_settings.exposure=-.24 if dark else -.55
mood(False)
s.render.use_persistent_data=True;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_adaptive_sampling=True;s.cycles.use_denoising=True;s.cycles.max_bounces=10;s.cycles.transmission_bounces=8;s.cycles.diffuse_bounces=3;s.cycles.sample_clamp_indirect=7
s.view_settings.view_transform='AgX'
s.render.resolution_x=1700;s.render.resolution_y=2048;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for device in prefs.devices:device.use=device.type=='OPTIX'
s.cycles.device='GPU'




