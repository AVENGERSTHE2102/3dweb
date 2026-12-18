from PIL import Image
import numpy as np,json
rng=np.random.default_rng(72)
library={}
for key,rgb,rough,metal,amp in [('Basalt',[65,73,85],.34,.72,3),('Titanium',[106,110,120],.39,.64,5),('Granite',[167,161,150],.68,0,16),('Travertine',[209,192,165],.23,0,11),('Cement',[173,171,163],.7,0,9),('Road',[56,57,61],.44,0,11),('Walnut',[133,83,47],.43,0,12)]:
 n=2048 if key in ['Granite','Titanium','Travertine'] else 1024
 def field(x,y):
  a=rng.normal(size=(y,x)).astype('f')
  return np.array(Image.fromarray(np.pad(a,1,mode='wrap')).resize(((x+2)*n//x,(y+2)*n//y),Image.Resampling.BICUBIC))[n//y:n//y+n,n//x:n//x+n]
 h=rng.normal(size=(n,n)).astype('f')*.6
 if metal:h+=field(8,n)*.65
 elif key=='Walnut':h+=field(256,8)+field(64,4)
 else:h+=field(128,128)*.45+field(8,8)*.55
 if key=='Travertine':h-=np.exp(-abs(field(8,4)+h*.05)*18)*5
 def byte(x):return np.clip(x,0,255).astype('uint8')
 maps={'color':byte(rgb+h[:,:,None]*amp),'rough':byte(rough*255+h*6)}
 v=np.stack([(np.roll(h,1,j)-np.roll(h,-1,j))*(.015 if metal else .07) for j in (1,0)]+[np.ones_like(h)],2)
 maps['normal']=byte(127.5+127.5*v/np.linalg.norm(v,axis=2,keepdims=True))
 for k,a in maps.items():
  im=Image.fromarray(a);im.save('textures/master/'+key+'_'+k+'.png',compress_level=2)
  if k=='color':im.resize((256,256)).save('textures/web/'+key+'_'+k+'.png')
 library[key]=dict(rgb=rgb,roughness=rough,metallic=metal,size=n)
json.dump(library,open('specifications/surfaces.json','w'),indent=2)
