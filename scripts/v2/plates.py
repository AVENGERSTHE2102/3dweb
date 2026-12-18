from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
base=Path('renders/v2')
def plate(name,cols,rows):
 out=Image.new('RGB',(2208,2690),'#111820');d=ImageDraw.Draw(out)
 def label(x,y,t,n=24,bold=False,ink='#F0EEE7'):
  d.text((x,y),t,font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',n),fill=ink)
 label(60,46,'72 WEST',42,True);label(335,60,'/   ARCHITECTURAL STUDY     +     02',21,False,'#BCA98A')
 for j,col in enumerate(cols):label(60+j*1060,126,col,27,True)
 for i,(caption,files) in enumerate(rows):
  y=185+i*1230
  label(60,y,caption,22,False,'#BCA98A')
  for j,f in enumerate(files):
   im=Image.open(f).convert('RGB');im=ImageOps.contain(im,(1028,1140),Image.Resampling.LANCZOS)
   out.paste(im,(60+j*1060+(1028-im.width)//2,y+41+(1140-im.height)//2))
 out.save(base/(name+'.png'))
plate('reference-comparison',['Supplied concept','V2   /   Cycles'],[('01    Blue hour',['references/perspective-reference.webp',base/'hero-night.png']),('02    Front elevation',['references/front-reference.webp',base/'front.png'])])
plate('before-after',['V1   /   Baseline','V2   /   Revised'],[('01    Blue hour',['renders/final/night.png',base/'hero-night.png']),('02    Daylight',['renders/final/day.png',base/'hero-day.png'])])
