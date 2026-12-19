import re,zipfile,hashlib,sys,math,json
from pathlib import Path
import numpy as np
from frame import local,points,normals,R
from fit import unit
base=Path.cwd()
for filename in sys.argv[1:]:
 wd=base;name=filename
 z=zipfile.ZipFile(filename)
 g=z.read('Metadata/plate_1.gcode')
 assert z.testzip() is None and hashlib.md5(g).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
 assert b'key="outside" value="false"' in z.read('Metadata/slice_info.config')
 cfg=dict(l[2:].split(' = ',1) for l in g[:120000].decode().splitlines() if l.startswith('; ') and ' = ' in l)
 for k,v in {'curr_bed_type':'Textured PEI Plate','printer_settings_id':'Bambu Lab P1S 0.4 nozzle','filament_type':'ASA','filament_flow_ratio':'0.9975','filament_max_volumetric_speed':'8.8','fan_max_speed':'35','layer_height':'0.16','wall_loops':'4','nozzle_temperature':'265','textured_plate_temp':'100','textured_plate_temp_initial_layer':'100'}.items():assert cfg[k]==v,(k,cfg[k])
 support=[];bounds=[];ft='';layer=0;x=y=0
 pat=re.compile(r'([XYEIJK])(-?[.\d]+)')
 for l in g.decode().splitlines():
  if l.startswith('; Z_HEIGHT:'):layer=float(l.split()[-1]);continue
  if l.startswith('; FEATURE:'):ft=l[11:];continue
  if not layer or not l.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
  data={k:float(v) for k,v in pat.findall(l.split(';')[0])}
  a,b=x,y;x=data.get('X',x);y=data.get('Y',y)
  if data.get('E',0)<=0 or (a==x and b==y) or ft=='Custom':continue
  arc='I' in data
  if arc:
   cx=a+data['I'];cy=b+data['J'];r=math.hypot(cx-a,cy-b)
   start=math.atan2(b-cy,a-cx);d=math.atan2(y-cy,x-cx)-start
   d=d%(2*math.pi) if l.startswith('G3') else -((-d)%(2*math.pi))
   n=max(1,math.ceil(abs(d*r)/.25))
   pts=[(cx+r*math.cos(start+d*i/n),cy+r*math.sin(start+d*i/n),layer) for i in range(n+1)]
  elif ft.startswith('Support') or layer<.3:
   n=max(1,math.ceil(math.hypot(x-a,y-b)/.25))
   pts=[(a+(x-a)*i/n,b+(y-b)*i/n,layer) for i in range(n+1)]
  else:pts=[(a,b,layer),(x,y,layer)]
  if ft.startswith('Support'):support.extend(pts)
  bounds.extend(pts if arc or layer<.3 else [pts[0],pts[-1]])
 q=np.array(bounds);print(name,q.min(0),q.max(0),'excluded',((q[:,0]<18.35)&(q[:,1]<28.35)).sum(),'prime',(((q[:,1]<2.1)|((q[:,0]>239)&(q[:,0]<241)&(q[:,1]<11.6)))&(q[:,2]<.45)).sum())
 print('first',q[q[:,2]<.25].min(0),q[q[:,2]<.25].max(0))
 if not support:continue
 a,b,h=np.asarray(support).T
 p=np.column_stack(((317.5-(a-24)*2**.5+338.5-h*2**.5)/2,222.25-b,(-21-(a-24)*2**.5+h*2**.5)/2))
 print('support',p.shape,p.min(0),p.max(0))
 np.save(wd/'support.npy',p)
 u,_,vt=np.linalg.svd([[.006708,-.461266,-.887237],[-.999912,.007029,-.011214],[.011409,.887234,-.461178]])
 x,y,w=((p-[110.3087,91.985,-54.5123])@(u@vt)).T
 for sx in (-1,1):
  for sy in (-1,1):
   dx=sx*x-86.85;dy=sy*y-49.2
   print(sx,sy,'bore',sum((np.hypot(dx,dy)<2)&(w<-4)&(w>-14)),'nut',sum((dx>-3.6)&(dx<21)&(abs(dy)<3.2)&(w<-6.9)&(w>-10.3)))
 for o,n in zip(local(points),normals@R):
  a=unit(np.cross([0,1,0],n));b=np.cross(n,a)
  h=(p-o)@n
  print('slot',np.sum((np.hypot((p-o)@a,np.maximum(0,abs((p-o)@b)-1.5))<3.3)&(h>.7)&(h<9.8)))
 from clamp import center,up,inward,width,travel,thickness
 rel=p-center
 depth=rel@inward
 distance=np.hypot(np.maximum(0,abs(rel@up)-travel/2),rel[:,1])
 hits=((distance<width/2+.25)&(depth>-.1)&(depth<thickness+.1)).sum()
 print('M5 slot support paths',hits)
 assert not hits
