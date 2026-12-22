import numpy as np, cadquery as cq,json,csv
from pathlib import Path
q=np.load('hardware.npz')['xyz']
lines=[]
def outline(name,p,tier='fit'):
 lines.append(dict(name=name,tier=tier,points=np.array(p).round(5).tolist()))
def save(name,pieces):
 path=name+'.step';cq.exporters.export(cq.Compound.makeCompound(pieces),path)
 assert cq.importers.importStep(path).val().isValid()
from OCP.gp import gp_Ax3,gp_Pnt,gp_Dir,gp_Cylinder
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from scipy.optimize import least_squares
def unit(d):return np.array(d)/np.linalg.norm(d)
plug=np.array([380.452,334.786,-134.812]),unit([-.23826,.27696,.93087])
sensor=np.array([353.856,267.139,-193.013]),unit([-.03168,.94625,-.32189])
stud=np.array([443.425,278.997,-103.626]),unit([.20711,.06071,.97643])
audit={}
hidden=[]
def cylinder(name,frame,r,a,b,lo,hi,expected):
 p,d=frame
 u=unit(np.cross(d,[1,0,0]));v=np.cross(d,u)
 w=q-p;s=w@d;rho=np.linalg.norm(w-np.outer(s,d),axis=1)
 mask=(s>lo)&(s<hi)&(abs(rho-r)<.6)
 err=abs(rho[mask]-r)
 assert abs(len(err)-expected)<12,(name,len(err))
 # Longest contiguous set of supported 5-degree bins, no bridging missing sectors.
 theta=np.arctan2(w[mask]@v,w[mask]@u)
 counts,edges=np.histogram(theta,72,range=(-np.pi,np.pi))
 ok=counts>=8
 def length(i):
  return next((j for j in range(72) if not ok[(i+j)%72]),72)
 span,i=max((length(i),i) for i in range(72))
 assert span>=20,(name,span)
 l=edges[i];h=l+span*np.pi/36
 ax=gp_Ax3(gp_Pnt(*p),gp_Dir(*d),gp_Dir(*u))
 def patch(l,h):return cq.Face(BRepBuilderAPI_MakeFace(gp_Cylinder(ax,r),l,h,a,b).Face())
 save(name,[patch(l,h)])
 if span<72:hidden.append(patch(h,l+2*np.pi))
 outline(name+' axis',[p+a*d,p+b*d])
 t=np.linspace(l,h,81)
 for j,k in enumerate([a,b]):outline(name+' arc '+str(j+1),p+k*d+r*(np.outer(np.cos(t),u)+np.outer(np.sin(t),v)))
 audit[name]=dict(points=len(err),median_p90_mm=np.percentile(err,[50,90]).tolist(),arc_deg=span*5,radius=r,stations=[a,b],check_window=[lo,hi],origin=p.tolist(),direction=d.tolist())
cylinder('Plug bung',plug,12.919,-21,-9.95,-20.5,-10.5,4241)
cylinder('Plug flange',plug,13.181,-9.95,-7.32,-9.6,-7.7,1532)
cylinder('Sensor bung',sensor,12.872,0,11.78,.8,9.6,3885)
cylinder('Sensor barrel',sensor,8.820,-31.6,-9.26,-30.7,-10.1,7919)
cylinder('Sensor rear barrel',sensor,7.596,-45.1,-33.6,-44.4,-33.9,3428)
cylinder('Clamp stud',stud,3.780,-35.1,-1.4,-34.5,-1.6,5191)
save('Inferred circumferences',hidden)
p,d=plug;n=unit([-.23343,.28462,.92979]);w=q-p;z=w@n
mask=(np.linalg.norm(w-np.outer(z,n),axis=1)<8)&(abs(z)<1)
sample=w[mask]
t=least_squares(lambda x:sample@unit([*x[:2],1])-x[2],[0,0,0],loss='soft_l1',f_scale=.08).x
angle=lambda a,b:float(np.degrees(np.arccos(unit(a)@unit(b))))
dev=angle(n,[*t[:2],1])
assert dev<1 and abs(t[2])<.1
audit['Plug face reference']=dict(points=len(sample),median_mm=float(np.median(abs(z[mask]))),refit_angle_deg=dev,refit_offset_mm=float(t[2]),old_angle_deg=angle(n,[.0866719,-.0268622,1]),normal=n.tolist())
save('Plug face reference',[cq.Face.makeFromWires(cq.Wire.makeCircle(8.94,cq.Vector(*p),cq.Vector(*n)))])
outline('Plug face normal',[p,p+15*n])
def hexagon(name,frame,base,normal,af,a,b):
 p,d=frame;u=unit(normal-np.dot(normal,d)*d);v=np.cross(d,u)
 t=np.arange(6)*np.pi/3+np.pi/6
 x=np.array(base)+af/np.sqrt(3)*(np.outer(np.cos(t),u)+np.outer(np.sin(t),v))
 def wire(k):return cq.Wire.makePolygon([cq.Vector(*point) for point in x+k*d],close=True)
 save(name+' inferred hex',[cq.Face.makeRuledSurface(wire(a),wire(b))])
 outline(name+' AF',[base-u*af/2,base+u*af/2],'inferred')
hexagon('Plug',plug,[380.106,334.558,-134.832],[.9712,.0772,.2256],18.65,-7.32,0)
hexagon('Sensor',sensor,sensor[0],[.075,.3234,.9433],21.77,-9.26,0)
hexagon('Stud nut',stud,stud[0]-35.1*stud[1],[.9761,.0544,-.2104],13.02,-8.1,0)
Path('validation.json').write_text(json.dumps(audit,indent=2))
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
