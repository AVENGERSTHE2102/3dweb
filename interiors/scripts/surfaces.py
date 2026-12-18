from pathlib import Path
import numpy as np,json,struct,io,sys
from PIL import Image
rng=np.random.default_rng(72)
def field(n,k,j):
 a=Image.fromarray(rng.random((j,k),dtype=np.float32))
 return np.asarray(a.resize((n,n),Image.Resampling.BICUBIC))
def tex(key,n):
 y,x=np.mgrid[:n,:n]/n
 f=field(n,7,7);noise=field(n,n,n)-.5
 if key in ('Marble','Stone'):
  f=field(n,3,4)+.16*field(n,12,12)+.049*field(n,46,46)+.014*field(n,128,128)
  vein=np.exp(-np.abs(f-.58)*48)
  a=237+28*(f-.5)-67*vein+noise*6
 elif key in ('Oak','Ash'):
  a=228+25*f+25*(field(n,4,82)-.5)+10*np.cos(340*y+f*13+field(n,6,9)*5)+8*noise
 else:a=231+12*np.sin(586*x)+7*np.sin(586*y)+18*noise
 a=(a+a[:,::-1]+a[::-1,:]+a[::-1,::-1])/4 if key=='Linen' else a
 for axis in [0,1]:
  a=np.swapaxes(a,axis,0);k=n//10
  for i in range(k):
   z=.5*(1-i/k)**2;r=a[i].copy();a[i]=r*(1-z)+a[-i-1]*z;a[-i-1]=a[-i-1]*(1-z)+r*z
  a=np.swapaxes(a,axis,0)
 file=Path('materials/'+key+'.png');Image.fromarray(np.clip(a,0,255).astype('uint8')).save(file)
 return file.read_bytes()
maps={k:tex(k,512 if k in ('Marble','Stone','Oak') else 256) for k in ['Marble','Stone','Oak','Ash','Linen']}
for name in sys.argv[1:]:
 path=Path('exports/'+name+'.glb')
 src=path.read_bytes();size=struct.unpack_from('<I',src,12)[0];g=json.loads(src[20:20+size]);data=bytearray(src[28+size:])
 if 'images' in g:continue
 g['images']=[];g['textures']=[]
 for m in g['materials']:
  k=m['name']
  if k not in maps:continue
  payload=maps[k];index=len(g['images'])
  g['images'].append(dict(name=k,mimeType='image/png',bufferView=len(g['bufferViews'])))
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(payload)))
  data.extend(payload);data.extend(bytes(-len(data)%4))
  g['textures'].append(dict(source=index))
  m['pbrMetallicRoughness']['baseColorTexture']=dict(index=index)
 g['buffers'][0]['byteLength']=len(data)
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 out=struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data
 tmp=Path('temp/'+name+'.glb');tmp.write_bytes(out);tmp.replace(path)
