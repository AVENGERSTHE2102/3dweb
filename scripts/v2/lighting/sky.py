import numpy as np
def dome(key,dusk):
 # Lat-long atmospheric radiance. Sample fractal strata projected on a distant cloud deck.
 W=2048;H=W//2
 rng=np.random.default_rng(721)
 lon=(np.arange(W,dtype='f')/W-.5)*2*pi
 elev=(np.arange(H,dtype='f')[:,None]/H-.5)*pi
 z=np.maximum(.001,np.sin(elev));d=np.cos(elev)/(z+.075)
 X=d*np.cos(lon);Y=d*np.sin(lon)
 def noise(x,y):
  fld=rng.standard_normal((512,512),dtype='f');u=x%1;v=y%1
  u=u*u*(3-2*u);v=v*v*(3-2*v);a=np.floor(x).astype('i');b0=np.floor(y).astype('i')
  def f(i,j):return fld[(a+i)%512,(b0+j)%512]
  return (1-v)*(f(0,0)*(1-u)+f(1,0)*u)+v*(f(0,1)*(1-u)+f(1,1)*u)
 cloud=sum(noise(X*1.7*2**i,Y*1.4*2**i)*(.59**i) for i in range(8))
 def rgb(values):return np.array(values,dtype='f')
 def tint(power,values):return power[...,None]*rgb(values)
 if dusk:
  c=rgb([.037,.083,.23])+tint(np.exp(-4.5*z),[.65,.83,1.63])+tint(np.exp(-14*z),[12,5.16,1.2])
  clouds=rgb([.033,.062,.173])+tint(np.exp(-6*z),[1.58,.84,.55])
 else:
  c=rgb([.15,.46,1.25])+tint(np.exp(-4*z),[2.25,2.6,2.65])
  clouds=rgb([2.75,3.1,3.42])
 density=np.clip((cloud+.29)*.72,0,1)*(.83 if dusk else .75)*np.exp(-1.35*z)
 c=c+(clouds-c)*density[...,None]
 c+=tint(np.maximum(0,.5+.5*np.cos(lon-.91))**22*np.exp(-8*z),[2,1.12,.57])
 if dusk:
  # Fine, backlit low-altitude cloud streaks
  deck=np.clip((cloud-.24)*.76,0,1)*np.exp(-((z-.22)/.172)**2)
  c=c*(1-.71*deck[...,None])+tint(deck,[.084,.075,.18])
 c[:H//2]=rgb([.11,.12,.13])
 im=b.data.images.new(key+' | atmosphere',width=W,height=H,float_buffer=True)
 im.file_format='OPEN_EXR';im.filepath_raw=str(base/'temp/v2'/(key+'.exr'))
 rgba=np.ones((H,W,4),'f');rgba[:,:,:3]=c;im.pixels.foreach_set(rgba.ravel());im.save()
 w=b.data.worlds.new(key);w.use_nodes=True;w.use_fake_user=True
 n=w.node_tree.nodes;tex=n.new('ShaderNodeTexEnvironment');tex.image=im;tex.location=(-640,200)
 w.node_tree.links.new(tex.outputs[0],n.get('Background').inputs[0])
 return w




