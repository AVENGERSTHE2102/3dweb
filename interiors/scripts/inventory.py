import os,json,hashlib,pathlib,sys
P=pathlib.Path
d={}
for root,dirs,files in os.walk('..'):
 dirs[:]=[x for x in dirs if x not in ('interiors' if root=='..' else '', '.next','.npm','.tmp','temp','__pycache__','.git','.cache','node_modules')]
 for f in files:
  p=P(root)/f
  digest=hashlib.sha256()
  with p.open('rb') as h:
   for chunk in iter(lambda:h.read(1048576),b''):digest.update(chunk)
  d[str(p)]=digest.hexdigest()
b=P('reports/baseline.json')
if not b.exists():b.write_text(json.dumps(d))
else:
 old=json.loads(b.read_text());diff=[k for k in old.keys()|d.keys() if old.get(k)!=d.get(k)]
 P('reports/preservation.json').write_text(json.dumps(dict(files=len(d),changes=diff)));print(len(diff),'changed')
print(len(d))

