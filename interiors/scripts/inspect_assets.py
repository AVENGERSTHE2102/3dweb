import bpy as b,json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
def keys():return json.loads((root/'cameras'/(Path(b.data.filepath).stem+'.json')).read_text())['keys']
def set_view(context,i):
 s=context.scene;k=keys()[i];s.frame_set(k['frame'])
 for o in s.objects:
  if o.type=='MESH':
   o.hide_set(any(' '+a+' ' in o.name for a in k['hide']))
   o.select_set(o.parent is not None and o.parent.name==k['label'])
  elif o.type in ('LIGHT','CAMERA','EMPTY'):o.hide_select=True
 for a in context.screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_extras=False;sp.overlay.show_floor=False;sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.show_region_ui=True
class WestAction(b.types.Operator):
 bl_idname='west.change'
 bl_label='Inspect 72 West'
 cmd:b.props.StringProperty()
 def execute(self,context):
  action,value=self.cmd.split(':')
  if action=='shot':set_view(context,int(value))
  if action=='toggle':
   objects=[o for o in context.scene.objects if o.type=='MESH' and (' '+value+' ' in o.name or (o.parent and o.parent.name==value))]
   state=any(not o.hide_get() for o in objects)
   for o in objects:o.hide_set(state)
  return {'FINISHED'}
class WestPanel(b.types.Panel):
 bl_label='72 West | Study'
 bl_idname='WEST_PT_assets'
 bl_space_type='VIEW_3D'
 bl_region_type='UI'
 bl_category='72 West'
 def draw(self,context):
  l=self.layout
  if not (root/'cameras'/(Path(b.data.filepath).stem+'.json')).exists():return
  l.label(text='Camera / reset visibility')
  for i,k in enumerate(keys()):l.operator('west.change',text=k['label']).cmd='shot:'+str(i)
  l.separator();l.label(text='Show or hide')
  for k in ['Ceiling','External','Partitions','Doors','Core','Furniture','ProposedFurniture']+[o.name for o in context.scene.objects if o.type=='EMPTY' and o.name.startswith(('Office','Suite'))]:
   if any(' '+k+' ' in o.name for o in context.scene.objects):l.operator('west.change',text=k).cmd='toggle:'+k
for cls in [WestAction,WestPanel]:b.utils.register_class(cls)
def start():
 set_view(b.context,1)
 return None
if not b.app.background:b.app.timers.register(start,first_interval=.45)
