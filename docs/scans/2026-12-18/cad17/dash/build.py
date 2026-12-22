from pathlib import Path
import numpy as np, json, csv, trimesh as tm, cadquery as cq, ezdxf
from scipy.optimize import least_squares
here=Path(__file__).resolve().parent
root=here.parents[1]
src=root/'Master assembly 15/Evidence/Steering'
cfg=json.loads((here/'parameters.json').read_text())
p=np.loadtxt(src/'centers.csv',delimiter=',',skiprows=1)
c=p.mean(0)
_,_,V=np.linalg.svd(p-c)
unit=lambda v:v/np.linalg.norm(v)
n=V[-1]*np.sign(V[-1,2])
f=(p[2:]-p[:2]).mean(0);f=unit(f-n*(f@n))
l=np.cross(n,f)
R=np.array([f,l,n]).T
print('reference',c,R,(p-c)@R)
lines=[]
def line(name,pts,tier='fit'):
 lines.append(dict(name=name,points=np.asarray(pts).round(5).tolist(),tier=tier))
def export(name,shapes):
 obj=cq.Compound.makeCompound(shapes)
 path=here/(name+'.step')
 cq.exporters.export(obj,str(path))
 chk=cq.importers.importStep(str(path)).val()
 assert chk.isValid()
 print(name,len(chk.Faces()),len(chk.Edges()))
def wire(pts):
 return cq.Wire.makePolygon([cq.Vector(*a) for a in pts],close=False)
def plane(pts):return cq.Face.makeFromWires(wire(pts))
heads=[];rows=[];norms=[]
for i,center in enumerate(p):
 data=np.load(src/f'patch{i}.npz');a=data['q'];r=data['R'];k=(a[:,2]>4.2)&(data['norm'][:,2]>.8)
 coef=least_squares(lambda b:a[k,:2]@b[:2]+b[2]-a[k,2],[0,0,7],loss='cauchy',f_scale=.12).x
 err=a[:,:2]@coef[:2]+coef[2]-a[:,2];k &= abs(err)<.4
 normal=r@unit(np.r_[-coef[:2],1]);norms.append(normal)
 u=unit(np.cross(l,normal));w=np.cross(normal,u)
 points=a[k]@r.T+data['origin']
 extent=np.percentile((points-center)@np.stack([u,w]).T,[1,99],axis=0)
 # Inscribed reference square. This is a datum marker inside the head.
 size=min(np.abs(extent).ravel())*.58
 square=center+np.array([[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]])@np.array([u,w])*size
 heads.append(plane(square));line(f'Head {i+1} face datum',square)
 line(f'Head {i+1} normal',[center,center+normal*14])
 rows.append([i+1,*center,*((center-c)@R),*normal,k.sum(),np.percentile(abs(err[k]),95)])
print('normals',norms)
print('row tilt difference',np.degrees(np.arccos(unit(np.mean(norms[:2],0))@unit(np.mean(norms[2:],0)))))
with (here/'fasteners.csv').open('w') as h:
 wr=csv.writer(h);wr.writerow('id X Y Z forward lateral off_plane nx ny nz samples p95_mm'.split());wr.writerows(rows)
rect=p[[0,1,3,2,0]]
ref=rect-np.outer((rect-c)@n,n)
for a,b in [(0,1),(2,3),(0,2),(1,3),(0,3),(1,2)]:line(f'Head pitch {a+1}–{b+1}',p[[a,b]],'measured')
line('Head centres',rect,'measured');line('Head datum perimeter',ref)
export('Head references',heads+[plane(ref)])
angles=np.linspace(0,np.pi*2,129)
def pt(b,x):return np.array([x,b[0]+x*b[2],b[1]+x*b[3]])
for key in ['outer','inner']:
 b=cfg[key];start,end=[pt(b,x) for x in b[-2:]];axis=unit(end-start)
 line(key+' fitted axis',[start,end])
 cyl=cq.Solid.makeCylinder(b[4],np.linalg.norm(end-start),cq.Vector(*start),cq.Vector(*axis))
 export(key+' jacket reference',[a for a in cyl.Faces() if a.geomType()=='CYLINDER'])
line('Unobserved transition',[pt(cfg['outer'],-118),pt(cfg['inner'],-23)],'inferred')
b=cfg['outer'];slope=np.array(b[2:4]);long=unit(slope);short=np.array([-long[1],long[0]])
def section(x,r):
 return pt(b,x)+np.column_stack([angles*0,r*(np.outer(np.cos(angles),long)*np.sqrt(1+slope@slope)+np.outer(np.sin(angles),short))])
# Cross the original merged triangles against station planes
raw=root/'Footwell study 11/source'
vert=np.load(raw/'v.npy');t=np.load(raw/'t.npy')
O=np.array([-436.47,77.49,1476.83]);Y=np.array([.10626772,-.99024609,-.09011024])
X=unit(np.cross(Y,[-.988,-.107,-.114]));vert=(vert-O)@np.array([X,Y,np.cross(X,Y)]).T
k=((vert>[-255,180,-260])&(vert<[-100,570,120])).all(1)
m=tm.Trimesh(vert,t[k[t].all(1)],process=False);m.remove_unreferenced_vertices()
cut=[];trial=[]
with (here/'sections.csv').open('w') as h:
 wr=csv.writer(h);wr.writerow('X Y Z major minor triangles within_1mm_of_jacket extra_trial_band beyond_trial_band'.split())
 for x in cfg['stations']:
  center=pt(b,x);a=section(x,b[4]);a[-1]=a[0];g=section(x,b[4]+cfg['trial_extra_radial_mm']);g[-1]=g[0]
  line(f'Outer section {x}',a);line(f'Trial +{cfg["trial_extra_radial_mm"]} mm at {x}',g,'inferred')
  cut.append(wire(a));trial.append(wire(g))
  seg=tm.intersections.mesh_plane(m,[1,0,0],center)
  ds=np.linalg.norm(np.cross(seg.mean(1)-center,unit(np.r_[1,slope])),axis=1)-b[4]
  doc=ezdxf.new('R2010');doc.units=4;model=doc.modelspace()
  for name,color in [('SCAN',8),('JACKET',4),('TRIAL',30),('BAND',1)]:doc.layers.add(name,color=color)
  for j,e in zip(seg,ds):model.add_line(j[0,1:],j[1,1:],dxfattribs={'layer':'BAND' if 1<e<=cfg['trial_extra_radial_mm'] else 'SCAN'})
  for path,name in [(a,'JACKET'),(g,'TRIAL')]:model.add_lwpolyline(path[:-1,1:],close=True,dxfattribs={'layer':name})
  doc.saveas(here/f'Section {x}.dxf')
  wr.writerow([*center,2*b[4]*np.sqrt(1+slope@slope),2*b[4],len(seg),sum(abs(ds)<=1),sum((ds>1)&(ds<=cfg['trial_extra_radial_mm'])),sum(ds>cfg['trial_extra_radial_mm'])])
export('Jacket sections',cut);export('Trial sections',trial)
(here/'lines.json').write_text(json.dumps(lines))
