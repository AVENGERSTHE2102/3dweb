mat('Satin brass',(184,156,112),.28,.81)
mat('Smoke',(58,53,47),.48,.25)
mat('Weave',(172,155,129),.76)
mat('Linen',(188,178,159),.59)
mat('Porcelain',(194,190,184),.22,.08)
mat('Spruce',(31,75,39),.45)
mat('Olive',(116,147,45),.52)
mat('Aisle',(255,193,105),.34,0,3.4)
mat('Oat',(146,133,115),.78)
def finish(k,sc,strength,dist,rough=None,tint=None,aniso=None):
 if web:return
 a=mats[k];n=a.node_tree.nodes;links=a.node_tree.links;link=links.new
 p=n.get('Principled BSDF')
 coord=n.new('ShaderNodeTexCoord');coord.location=(-1340,-720)
 tex=n.new('ShaderNodeTexNoise');tex.location=(-900,-730);tex.inputs['Scale'].default_value=sc;tex.inputs['Detail'].default_value=4
 vec=coord.outputs['Object']
 if aniso:
  v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=aniso;v.location=(-1120,-680);link(vec,v.inputs[0]);vec=v.outputs[0]
 link(vec,tex.inputs[0])
 bump=n.new('ShaderNodeBump');bump.location=(-245,-500);bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
 if p.inputs['Normal'].links:link(p.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
 if rough:
  ramp=n.new('ShaderNodeMapRange');ramp.location=(-600,-950)
  for j,q in enumerate([.28,.72,*rough],1):ramp.inputs[j].default_value=q
  link(tex.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Roughness'])
 if tint:
  mix=n.new('ShaderNodeMixRGB');mix.location=(-370,360);mix.inputs[0].default_value=tint[0];mix.inputs[2].default_value=(*tint[1],1)
  link(p.inputs['Base Color'].links[0].from_socket,mix.inputs[1]);link(mix.outputs[0],p.inputs['Base Color'])
finish('Road',1.65,.37,.009,(.21,.417),(.25,(.028,.029,.03)),(1,3,1))
finish('Basalt',165,.16,.00043,(.245,.365),(.37,(.059,.056,.054)),(1,1,.1))
finish('Titanium',62,.13,.001,(.36,.53),(.45,(.104,.102,.109)))
finish('Granite',52,.33,.003,(.32,.49),(.26,(.28,.284,.29)))
finish('Walnut',12,.19,.001,(.36,.55),(.52,(.062,.045,.031)),(3,3,.14))
finish('Travertine',3,.09,.001,(.18,.28),(.44,(.68,.665,.638)))
finish('Cement',32,.3,.003)
for k in ['Nickel','Satin brass','Pearl','Ink']:finish(k,230,.13,.00042,None,None,(1,.05,.14))
for k in ['Weave','Oat','Leather','Fabric','Linen']:finish(k,156,.23,.00095)
for j in range(4):finish('IGU'+str(j),.66,.32,.0065)




