import bpy as b,json,os,hashlib,csv
from pathlib import Path
p=Path('blender/72west-master-v2.blend')
b.ops.wm.open_mainfile(filepath=str(p.absolute()))
s=b.context.scene
images={i.name:[list(i.size),bool(i.packed_file)] for i in b.data.images if i.type=='IMAGE'}
data=dict(size=p.stat().st_size,images=images,worlds=[w.name for w in b.data.worlds],views=[o.name for o in s.objects if o.type=='CAMERA'],leaves=len(b.data.collections['DecorativeEmblems'].objects))
for f in [1,689,720]:
 s.frame_set(f)
 data[str(f)]=[round(b.data.objects['Floor_%02d'%j].matrix_world.translation.z,3) for j in range(10)]
baseline=Path('temp/v2/baseline.csv')
if baseline.exists():
 rows=list(csv.DictReader(baseline.open(encoding='utf-8-sig')))
 data['checkedV1']=len(rows)
 data['changedV1']=[r['Path'] for r in rows if hashlib.sha256(Path(r['Path']).read_bytes()).hexdigest().upper()!=r['Hash']]
json.dump(data,open('reports/v2-check.json','w'),indent=2)
assert data['1']==data['720'] and data['689'][-1]>48 and data['leaves']==27
assert all(i[0][0] and i[1] for i in images.values()) and len(images)>=25
assert not data.get('changedV1')
