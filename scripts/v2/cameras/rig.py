def aim(o,pos,target,lens,shift=0):
 o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 o.data.lens=lens;o.data.shift_y=shift
def cam(name,*a):
 o=obj(name,b.data.cameras.new(name),cams);o.data.clip_end=600;aim(o,*a);return o
views={'front':((0,-175,8),(0,0,8),133,.243),'perspective':((-42,-52,2.3),(0,5,2.3),47.65,.372),'left':((-44,-46,8),(0,7,8),43,.23),'right':((32,-53,5),(0,5,5),41,.312),'entrance':((-5,-17,1.6),(1,1,1.6),34,.08),'facade':((-17,-20,30),(-6,1,30),52,.12),'elevated':((40,-54,52),(0,8,20),49,0),'rooftop':((-28,-21,69),(0,9,38),45,0),'rear':((0,92,15),(0,9,15),54,.08)}
views['glass']=((16,-16,13.4),(3.4,1,13.4),59,.09)
for name,params in views.items():cam(name,*params)
b.data.objects['front'].data.clip_start=121
b.data.objects['front'].data.shift_x=.0045
b.data.objects['perspective'].data.shift_x=-.021
s.camera=b.data.objects['perspective']
if not web:
 rig=cam('Dolly',*views['front']);rig.rotation_mode='QUATERNION'
 for j,(name,a,bv) in enumerate([('Reveal','entrance','left'),('Arc','left','right'),('Rise','entrance','facade'),('Detail','facade','facade'),('Levels','entrance','facade'),('Separation','elevated','elevated'),('Hero','right','perspective')]):
  f=j*120+1;s.timeline_markers.new(name,frame=f)
  for t in range(0,120,7):
   q=t/119
   v=[Vector(u).lerp(Vector(v),q) if isinstance(u,tuple) else u+(v-u)*q for u,v in zip(views[a],views[bv])]
   if j==1:v[0].y-=12*sin(pi*q)
   if j==3:v[0].x+=8*q
   if j==4:v=[(4,-14,7+29*q),(4,0,7+29*q),48,0]
   if j==5:v=[(42,-75,55),(0,8,27),39,0]
   if j==6:v[0].y-=9*sin(pi*q)
   rig.rotation_quaternion=(Vector(v[1])-Vector(v[0])).to_track_quat('-Z','Y');rig.location=v[0];rig.data.lens=v[2];rig.data.shift_y=v[3]
   for attr in ['location','rotation_quaternion']:rig.keyframe_insert(attr,frame=f+t)
   for attr in ['lens','shift_y']:rig.data.keyframe_insert(attr,frame=f+t)
 s.frame_end=840
 slider=obj('Floor spread | metres',None,controls);slider['gap']=0.
 for i in range(1,11):
  o=b.data.objects['Floor_%02d'%i if i<10 else 'Roof assembly']
  dr=o.driver_add('delta_location',2).driver;var=dr.variables.new();var.name='gap';var.targets[0].id=slider;var.targets[0].data_path='["gap"]';dr.expression=str(i)+'*gap'
 for f,d in [(600,0),(689,1.55),(720,0)]:slider['gap']=float(d);slider.keyframe_insert('["gap"]',frame=f)
 s.frame_set(1)









