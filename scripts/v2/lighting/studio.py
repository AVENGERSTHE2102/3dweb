day=coll('Lighting_Day',root);night=coll('Lighting_Night',root)
def light(c,name,pos,energy,color,size,target=None):
 data=b.data.lights.new(name,'SUN' if name=='Sun' else 'AREA')
 o=obj(name,data,c,pos);o.visible_transmission=False;o.visible_glossy=False;data.energy=energy;data.color=color
 if data.type=='SUN':data.angle=.083
 else:data.shape='DISK';data.size=size
 if target:o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 return o
wd=dome('Coastal daylight',False);wn=dome('After sunset',True)
light(day,'Sun',(-35,-47,46),6.25,(1,.84,.65),1,(0,0,0))
light(night,'Sky fill',(-9,-23,31),2400,(.52,.67,1),18,(0,4,16))
if not web:
 for i in range(10):
  z=4.58 if i==0 else 9.23+(i-1)*3.5
  for x in [-9,-3,3,10]:
   a=light(building,'3500K wash',(x,4,z),random.uniform(512,1445) if i else 1090,(1,.526,.207),3.6)
   a.parent=b.data.objects['Floor_%02d'%i];a.location.z-=a.parent['datum_m']
 for i in range(9):
  for x in [-9,2.5,11]:
   a=light(building,'Ceiling bounce',(x,3.24,2.73),random.uniform(138,398),(1,.61,.32),2.46,(x,4.82,3.63))
   a.parent=b.data.objects['Floor_%02d'%(i+1)]
 for sign in [-1,1]:
  for X in [15.6,18.5,22.5]:
   light(night,'Buxus',(sign*X,-4.68,.08),18,(1,.62,.22),.24,(sign*X,-3.3,.66))
  light(night,'Crown wash',(sign*(26 if sign<0 else 20),-2,1.44),370,(1,.56,.21),.62,(sign*(26 if sign<0 else 20),0,6))
 for j in range(9):
  for x in (-7.1,4,11.25):
   a=light(night,'Perimeter wash',(x,1.76,2.87),116+(j%3)*44,(1,.532,.19),1.94,(x,3.15,.61))
   a.parent=b.data.objects['Floor_%02d'%(j+1)]
 for x in [-12,-6,0,6,12]:light(night,'Entry',(x,-.64,4.61),290,(1,.64,.32),.67)
 for y in [4.62,7.87,11.52,13.75,17.36]:
  a=light(night,'Graze',(-14.94,y,6.48),385,(1,.56,.265),.32,(-14.09,y,10.9))
  a.data.spread=1.02
 for j in range(9):
  for y in (8.7,14.7):
   a=light(night,'Stairwell',(-12.8,y,2.82),random.uniform(230,498),(1,.54,.23),1.44)
   a.parent=b.data.objects['Floor_%02d'%(j+1)]
 for y in [4.6,8.78,12.8,16.8]:
  light(night,'Arcade',(-12.22,y,4.49),385,(1,.56,.238),2.7)
 for x in [-11,-6,0,6,11]:
  light(night,'Threshold',(x,-1.06,.38),33,(1,.61,.26),.28,(x,-2.06,-.43))
 light(night,'Lobby west',(-11.8,3.19,4.46),1040,(1,.61,.31),2.9)
 light(night,'Lobby east',(11.8,3.19,4.46),740,(1,.61,.31),2.9)
def mood(dark):
 s.world=wn if dark else wd;day.hide_render=dark;night.hide_render=not dark
 day.hide_viewport=dark;night.hide_viewport=not dark
 s.view_settings.exposure=-.09 if dark else -.63
mood(True)
s.view_settings.look='AgX - Medium High Contrast'
s.render.use_persistent_data=True;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_adaptive_sampling=True;s.cycles.use_denoising=True;s.cycles.max_bounces=10;s.cycles.transmission_bounces=8;s.cycles.diffuse_bounces=3;s.cycles.sample_clamp_indirect=7
s.view_settings.view_transform='AgX'
s.cycles.adaptive_threshold=.022;s.cycles.adaptive_min_samples=6;s.cycles.samples=48
s.render.resolution_x=1872;s.render.resolution_y=2048;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for device in prefs.devices:device.use=device.type=='OPTIX'
s.cycles.device='GPU'










