mats={};images={};desc={}
def mat(k,rgb,r=.5,m=0,e=0,glass=0,maps=False):
 a=b.data.materials.new(k);mats[k]=a;a.use_nodes=True
 n=a.node_tree.nodes;link=a.node_tree.links.new;p=n.get('Principled BSDF')
 color=[(v/255)**2.2 for v in rgb]+[1]
 a.diffuse_color=color;p.inputs['Base Color'].default_value=color;p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r
 if glass:
  p.inputs['IOR'].default_value=1.52
  p.inputs['Coat Weight'].default_value=.15 if k=='IGU3' else (.56,.71,.47)[int(k[-1])]
  p.inputs['Coat IOR'].default_value=1.71;p.inputs['Coat Roughness'].default_value=.035
  if web:
   p.inputs['Alpha'].default_value=.145;a.surface_render_method='BLENDED';a.diffuse_color=(*color[:3],.145)
  else:
   p.inputs['Transmission Weight'].default_value=glass
   mix=n.new('ShaderNodeMixShader');mix.location=(430,240)
   ray=n.new('ShaderNodeLightPath');ray.location=(-320,650)
   clear=n.new('ShaderNodeBsdfTransparent');clear.location=(70,560);clear.inputs[0].default_value=(.77,.82,.86,1)
   link(ray.outputs['Is Shadow Ray'],mix.inputs[0]);link(p.outputs[0],mix.inputs[1]);link(clear.outputs[0],mix.inputs[2])
   out=n.get('Material Output');out.location=(670,200);link(mix.outputs[0],out.inputs[0])
 if web and k in ['Plaster','Oat','Porcelain','Walnut','Travertine']:
  p.inputs['Emission Color'].default_value=(1,.56,.245,1);p.inputs['Emission Strength'].default_value=.33 if k=='Plaster' else .135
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
for j,c in enumerate([(228,239,246),(232,242,247),(222,236,242),(248,250,251)]):mat('IGU'+str(j),c if not web else (133,157,173),.018+.004*j,.0,glass=1)
mat('Ink',(26,31,39),.29,.67);mat('Nickel',(186,185,179),.26,.84);mat('Pearl',(249,248,238),.28,.32,.55)
mat('Plaster',(223,215,199),.74);mat('Leather',(85,64,53),.45);mat('Fabric',(62,70,80),.83);mat('Foliage',(68,106,46),.78);mat('Lime',(127,155,57),.72)
mat('LED',(255,209,153),.35,0,9);mat('Cove',(255,217,170),.35,0,5);mat('Screen',(61,86,99),.25,.22,.22)
if not web:json.dump(dict(fields=['sRGB8','roughness','metallic','emission','transmission'],materials=desc),open('specifications/material-v2.json','w'),indent=2)





