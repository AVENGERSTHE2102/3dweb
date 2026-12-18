cfg={'night':('perspective',True,.914),'day':('perspective',False,.914),'front':('front',False,.841),'glass':('glass',True,1.2),'entrance':('entrance',True,1.6),'facade':('facade',False,.94)}
s.cycles.adaptive_min_samples=6;s.cycles.adaptive_threshold=.022
s.cycles.samples=48;s.render.resolution_x=1872
for tag in args[1:]:
 view,dark,ratio=cfg[tag];mood(dark);s.camera=b.data.objects[view]
 h=round((2048 if final else 740)/max(1,ratio));w=round(h*ratio)
 s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=48 if final else 7
 name={'day':'hero-day','night':'hero-night','glass':'glass-closeup','facade':'facade-closeup'}.get(tag,tag) if final else 'studies/'+stage+'-'+tag
 s.render.filepath=str(base/'renders/v2'/(name+'.png'));t=time.time()
 b.ops.render.render(write_still=True)
 with open('reports/timings-v2.csv','a') as f:print(name,w,h,s.cycles.samples,round(time.time()-t,2),sep=',',file=f)
