import json,struct,io,numpy as np,hashlib
from PIL import Image
from pathlib import Path
f=Path('exports/72west-v2.glb').read_bytes()
magic,version,size,n,typ=struct.unpack_from('<4sIII4s',f)
assert magic==b'glTF' and size==len(f) and version==2 and typ==b'JSON'
g=json.loads(f[20:20+n]);length,kind=struct.unpack_from('<I4s',f,20+n)
binary=f[28+n:];assert len(binary)==length and kind==b'BIN\0'
def data(i):
 v=g['bufferViews'][i];p=v.get('byteOffset',0);q=p+v['byteLength'];assert q<=length
 return binary[p:q]
def read(i):
 a=g['accessors'][i];d={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
 w={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
 ar=np.frombuffer(data(a['bufferView']),d,a['count']*w,a.get('byteOffset',0)).reshape(-1,w)
 assert np.isfinite(ar).all()
 return ar
for im in g['images']:
 with Image.open(io.BytesIO(data(im['bufferView']))) as a:a.load();assert a.size==(256,256)
stats=dict(sha256=hashlib.sha256(f).hexdigest(),uniqueTriangles=0,degenerate=0,inverted=0,uvZero=0,duplicates=[],vertexRecords=0)
for mesh in g['meshes']:
 for p in mesh['primitives']:
  attr=p['attributes'];v=read(attr['POSITION']);uv=read(attr['TEXCOORD_0']);norm=read(attr['NORMAL']);ind=read(p['indices']).reshape(-1,3)
  assert len(norm)==len(v)==len(uv) and np.max(ind)<len(v) and np.max(abs(np.linalg.norm(norm,axis=1)-1))<.001
  a,b,c=v[ind].transpose(1,0,2);cross=np.cross(b-a,c-a)
  stats['uniqueTriangles']+=len(ind);stats['vertexRecords']+=len(v)
  stats['degenerate']+=int((np.linalg.norm(cross,axis=1)<1e-10).sum())
  stats['inverted']+=int(((norm[ind[:,0]]*cross).sum(1)<0).sum())
  a,b,c=uv[ind].transpose(1,0,2);x,y=(b-a).T;u,w=(c-a).T
  stats['uvZero']+=int((abs(x*w-y*u)<1e-12).sum())
seen=set()
def visit(i,offset):
 node=g['nodes'][i];xyz=offset+np.array(node.get('translation',[0,0,0]))
 assert node.get('scale',[1,1,1])==[1,1,1] and 'matrix' not in node and 'rotation' not in node
 if 'mesh' in node:
  key=node['mesh'],tuple(xyz.round(5))
  if key in seen:stats['duplicates'].append(node['name'])
  seen.add(key)
 for j in node.get('children',[]):visit(j,xyz)
for i in g['scenes'][0]['nodes']:visit(i,np.zeros(3))
images=[np.asarray(Image.open('renders/v2/web-'+n+'.png').convert('RGB'),dtype=float) for n in ['source','reimport']]
diff=abs(images[0]-images[1]);stats.update(rgb8MAE=diff.mean(),p99=float(np.percentile(diff,99)),max=float(diff.max()))
report=json.load(open('reports/roundtrip-v2.json'));assert report['before']==report['after']
json.dump(stats,open('reports/glb-check-v2.json','w'),indent=2)
assert not any(stats[k] for k in ['degenerate','inverted','uvZero','duplicates']),stats

