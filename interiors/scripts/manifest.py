from pathlib import Path as P
from PIL import Image
import json
assets={}
for f in sorted(P('exports').glob('*.glb')):
 n=f.stem
 a=json.loads(P('reports/'+n+'.json').read_text())
 a.update(master='blender/'+n+'.blend',model=str(f.as_posix()),spec='specifications/'+n+'.json',path='cameras/'+n+'.json',plates={})
 for suffix in ['iso','cutaway']+([] if 'floor' in n else ['interior']):
  p=P('renders/'+n+'-'+suffix+'.png')
  if p.exists():
   with Image.open(p) as im:
    im.verify();a['plates'][p.as_posix()]=im.size
 a['units']=list(json.loads(P(a['spec']).read_text())['rooms'])
 assets[n]=a
totals={k:sum(a[k] for a in assets.values()) for k in ['triangles','vertices','textureBytes','bytes','masterBytes','keys']}
totals['renders']=sum(len(a['plates']) for a in assets.values())
manifest=dict(assets=assets,totals=totals,unit='metre',up='Y',externalLevels=[0]+[round(6.2+3.5*i,1) for i in range(9)],switch='Cut from exterior entrance camera to lobby Entrance0. Switch at lift. Match Office01 through Office04 only to typical-floor. No spatial registration.',controller='scripts/tour.mjs')
P('reports/manifest.json').write_text(json.dumps(manifest,indent=2))
P('reports/checkpoint.txt').write_text(str(totals)+'\nUse ./build-interiors.ps1 -Resume to finish missing plates. See reports/assumptions.md.')
print(totals)
