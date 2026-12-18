from PIL import Image,ImageDraw,ImageFont
import json,os
s=json.load(open('specifications/building-spec.json',encoding='utf-8-sig'))['front']
for i,(name,w) in enumerate([('front',799),('perspective',868)]):
 a=Image.open('references/'+name+'-reference.webp').convert('RGB').resize((w,950))
 p='renders/comparisons/'+name
 b=a.copy();d=ImageDraw.Draw(b)
 def mark(points,label='',c='#00ffce'):
  d.line(points,fill=c,width=2)
  x,y=points[0];d.text((x+3,y+3),label,fill=c,stroke_width=2,stroke_fill='black',font=ImageFont.truetype('arial.ttf',15))
 if not i:
  for x,h,u,l in zip(s['edges'],s['crowns'],s['edges'][1:],['L 13.75','C 8.40','R 5.85']):mark([(x,739),(x,h),(u,h),(u,739)],l)
  for j,y in enumerate(s['bands']):mark([(90,y),(387,y)],str(j+1),'orange')
  for y in s['centralSlabs']:mark([(400,y),(536,y)])
  for x,y in s['leaves']:d.ellipse((x-21,y-24,x+21,y+24),outline='yellow',width=2)
  for y in [739,770,863]:mark([(100,y),(705,y)])
 else:
  mark([(90,790),(90,380),(253,35),(494,150),(494,760),(253,752),(90,790)],'return')
  mark([(519,760),(519,166),(622,211),(622,766)],'atrium')
  mark([(657,767),(657,124),(730,164),(730,770)],'tower')
  mark([(253,35),(253,884),(747,871)],'near corner','orange')
  for y in [245,318,394,467,542,618,691]:mark([(270,y),(480,761+(y-752)*.85)],'','orange')
 b.save(p+'-landmarks.png')
 f='renders/previews/'+name+'.png'
 if os.path.exists(f):
  r=Image.open(f).convert('RGB').resize(a.size);out=Image.new('RGB',(2*w,950));out.paste(a);out.paste(r,(w,0));out.save(p+'-pair.png');Image.blend(b,r,.48).save(p+'-registration.png')
