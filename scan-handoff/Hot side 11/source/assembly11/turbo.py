import numpy as np,trimesh as tm
from assembly11.sections import basis,o,d,e,f
from shapely.geometry import Point
from coords import O,G
from pathlib import Path
dest=Path('assembly11')
def save(n,ms):
 m=tm.util.concatenate(ms)
 print(n,m.bounds,len(m.faces))
 m.vertices=m.vertices@G.T+O;m.export(dest/(n+'.ply'))
def turn(profile):
 m=tm.creation.revolve(np.array([[r,x] for x,r in profile]),sections=112)
 m.vertices=m.vertices@basis[[1,2,0]]+o
 return m
def plate(holes,origin,A,B,N,th,rad,center,R,dr):
 c=Point(*center).buffer(R)
 for xy in holes:c=c.union(Point(*xy).buffer(rad))
 c=c.convex_hull
 for xy in holes:c=c.difference(Point(*xy).buffer(dr))
 c=c.difference(Point(*center).buffer(R-9))
 m=tm.creation.extrude_polygon(c,th,engine='earcut')
 m.vertices=m.vertices@np.array([A,B,N])+origin
 return m
def cyl(a,b,r,n=48):
 return tm.creation.cylinder(radius=r,segment=np.array([a,b]),sections=n)
def tube(a,b,r,ri):
 m=tm.creation.annulus(ri,r,height=np.linalg.norm(b-a),sections=80)
 m.apply_transform(tm.geometry.align_vectors([0,0,1],b-a));m.apply_translation((a+b)/2);return m
seat=18.5
C=np.array([504,320,-153])+d*seat
holes=np.genfromtxt(Path.home()/'Documents/TurboExo scans 2026-12-18/WRX study 09/Datums.csv',delimiter=',',skip_header=4,usecols=(2,3))
z0=(C-o)@d
ref={}
exec(Path('flange11/model.py').read_text().split('class Mesh:')[0],ref)
from shapely.geometry import Polygon
shape=Polygon(ref['plate'],ref['fasteners']+[ref['bore']+ref['opening_r'][:,None]*ref['directions']])
seatplate=tm.creation.extrude_polygon(shape,11,engine='earcut')
seatplate.vertices=seatplate.vertices@np.array([e,f,d])+C
ms=[seatplate]
# exhaust shoulder, cast scroll and split ridge
ms+=[turn([(z0+10,35),(z0+10,44),(-75,46),(-73,48),(-70,49),(-65,51),(-60,58),(-54,60),(-28,60),(-21,56),(-17,50),(-12,41),(-11,32),(-12,20)])]
ms+=[turn([(-64,46),(-63,56),(-61,64),(-58,68),(-54,69),(-31,70),(-28,71),(-26,71),(-25,69),(-21,67),(-17,62),(-14,57),(-11,43),(-14,38)])]
ms+=[turn([(-61,64),(-60,69),(-58,70),(-57,69),(-56,66)])]
A=np.array([564,263,-185]);B=np.array([0,1,0])
ms.append(plate([(0,39),(-47,-13),(47,-13)],A,[1,0,0],[0,0,1],B,11,11,(0,0),35,5.8))
ms.append(tube(A+B*10,A+B*50+[0,0,-13],33,26))
for x,z in [(0,39),(-47,-13),(47,-13)]:
 q=A+[x,11,z];ms.extend([cyl(q,q+2*B,10),cyl(q+2*B,q+9*B,8.7,6)])
# Avoid pushing the approximate scroll through the inlet plate.
for m in ms[1:3]:
 v=m.vertices.copy()
 v[:,1]=np.maximum(v[:,1],274.0)
 m.vertices=v
save('Turbine',ms)
save('Core',[turn([(-15,33),(-9,35),(-8,37),(-5,38.65),(5,38.65),(7,36),(8,30),(14,30),(15,44),(18,45),(20,45),(20,8)])])
save('Compressor',[turn([(17,29),(17,53),(18,58),(21,60),(23,60),(24,57),(32,60),(39,61),(45,59),(49,55),(52,49),(54,39),(56,33),(61,31.3),(75,31.3),(76,32),(80,32),(81,31),(82,31),(82,27),(52,27),(39,25),(29,16),(29,5)])])
