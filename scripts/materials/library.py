mats={};images={};desc={}
def mat(k,rgb,r=.5,m=0,e=0,glass=0,maps=False):
 a=b.data.materials.new(k);mats[k]=a;a.use_nodes=True
 n=a.node_tree.nodes;link=a.node_tree.links.new;p=n.get('Principled BSDF')
 color=[(v/255)**2.2 for v in rgb]+[1]
 a.diffuse_color=color;p.inputs['Base Color'].default_value=color;p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
 if glass:
  p.inputs['IOR'].default_value=1.51
  if web:
   p.inputs['Alpha'].default_value=.17;a.surface_render_method='BLENDED';a.diffuse_color=(*color[:3],.17)
  else:
   p.inputs['Transmission Weight'].default_value=glass
   mix=n.new('ShaderNodeMixShader');mix.location=(430,240)
   ray=n.new('ShaderNodeLightPath');ray.location=(-320,650)
   clear=n.new('ShaderNodeBsdfTransparent');clear.location=(70,560);clear.inputs[0].default_value=(.79,.87,.92,1)
   link(ray.outputs['Is Shadow Ray'],mix.inputs[0]);link(p.outputs[0],mix.inputs[1]);link(clear.outputs[0],mix.inputs[2])
   out=n.get('Material Output');out.location=(670,200);link(mix.outputs[0],out.inputs[0])
 if e:p.inputs['Emission Color'].default_value=color;p.inputs['Emission Strength'].default_value=e if not web else min(2,e)
 if maps:
  for j,(suffix,port) in enumerate([('color','Base Color'),('rough','Roughness'),('normal','Normal')][:1 if web else 3]):
   f=k+'_'+suffix+'.png';im=images[f]=b.data.images.load(str(base/'textures'/mode/f))
   if j:im.colorspace_settings.name='Non-Color'
   t=n.new('ShaderNodeTexImage');t.image=im;t.location=(-780,350-j*350);socket=t.outputs[0]
   if j==2:
    norm=n.new('ShaderNodeNormalMap');norm.location=(-410,-300);link(socket,norm.inputs['Color']);socket=norm.outputs[0]
   link(socket,p.inputs[port])
 desc[k]=[rgb,r,m,e,glass]
for k,d in json.load(open('specifications/surfaces.json')).items():mat(k,d['rgb'],d['roughness'],d['metallic'],maps=True)
for j,c in enumerate([(210,231,245),(217,236,248),(201,226,244),(243,248,251)]):mat('IGU'+str(j),c if not web else (100,153,192),.044+.005*j,.0,glass=.955)
mat('Ink',(26,31,39),.29,.67);mat('Nickel',(186,185,179),.26,.84);mat('Pearl',(249,248,238),.28,.32,.55)
mat('Plaster',(223,215,199),.74);mat('Leather',(85,64,53),.45);mat('Fabric',(62,70,80),.83);mat('Foliage',(68,106,46),.78);mat('Lime',(127,155,57),.72)
mat('LED',(255,206,150),.35,0,16);mat('Cove',(255,217,170),.35,0,5);mat('Screen',(61,86,99),.25,.22,.22)
if not web:json.dump(dict(fields=['sRGB8','roughness','metallic','emission','transmission'],materials=desc),open('specifications/material-spec.json','w'),indent=2)


