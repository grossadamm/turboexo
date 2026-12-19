import numpy as np, cadquery as cq,json,csv
from scipy.spatial import ConvexHull
from pathlib import Path
q=np.load('hardware.npz')['xyz']
lines=[]
def outline(name,p,tier='fit'):
 lines.append(dict(name=name,tier=tier,points=np.array(p).round(5).tolist()))
def save(name,pieces):
 path=name+'.step';cq.exporters.export(cq.Compound.makeCompound(pieces),path)
 assert cq.importers.importStep(path).val().isValid()
def side(name,a,b,r):
 a,b=np.array(a),np.array(b);axis=(b-a)/np.linalg.norm(b-a)
 cyl=cq.Solid.makeCylinder(r,np.linalg.norm(b-a),cq.Vector(*a),cq.Vector(*axis));save(name,[f for f in cyl.Faces() if f.geomType()=='CYLINDER'])
 outline(name+' axis',[a,b])
 u=np.cross(axis,[1,0,0]);u/=np.linalg.norm(u);v=np.cross(axis,u)
 ang=np.arange(101)*np.pi/50
 for i,p in enumerate([a,b]):outline(name+' ring '+str(i+1),p+r*(np.outer(np.cos(ang),u)+np.outer(np.sin(ang),v)))
def run(name,center,delta,half,r):
 a,b=np.array(center)-half*np.array(delta),np.array(center)+half*np.array(delta)
 side(name,a,b,r)
run('Clamp stud',[439.945,277.982,-120],[.212,.063,1],14,3.787)
run('Sensor barrel',[354.461,249,-186.865],[-.032,1,-.343],8,8.824)
x,y,z=q.T
top=lambda x,y:-136.9629078-.0866719283*(x-382)+.026862166*(y-331)
points=q[(x>368)&(x<396)&(y>316)&(y<344)&(z>-144)&(z<-130)&(abs(z-top(x,y))<.45)]
# Robust support boundary of the planar cap, without inferring a bore.
p=points[:,:2];ctr=np.median(p,0);p=p[np.linalg.norm(p-ctr,axis=1)<13.3]
h=p[ConvexHull(p).vertices];h=np.c_[h,top(*h.T)];h=np.vstack([h,h[0]])
outline('Plug top projected hull',h)
save('Plug face reference',[cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(*pt) for pt in h]))])
ref=Path('../../Exhaust study 05/centerline.csv')
path=np.loadtxt(ref,delimiter=',',skiprows=1,usecols=[2,3,4,5])
for k in ['Outlet','Bend','Flex']:
 pts=path[[r['part']==k for r in csv.DictReader(ref.open())],:3];outline('Exhaust '+k,pts,'inferred' if k!='Bend' else 'fit')
# Clamp crown outline in the nominalized outlet station frame
wires=[]
for i in range(9,19):
 x,y,z,r=path[i];a=np.linspace(0,2*np.pi,81);outline(f'V-band station {i}',np.c_[x+0*a,y+r*np.cos(a),z+r*np.sin(a)],'inferred')
 wires.append(cq.Wire.makeCircle(r,cq.Vector(x,y,z),cq.Vector(1,0,0)))
save('V-band inferred envelope',[cq.occ_impl.shapes.loft(wires,cap=False,ruled=True)])
Path('lines.json').write_text(json.dumps(lines))
print(len(points),len(h),len(lines))
