import numpy as np, trimesh as tm, sys, cadquery as cq
from trimesh.ray.ray_pyembree import RayMeshIntersector
from frame import R
m=tm.load(sys.argv[1])
q=np.load(sys.argv[2])
d=np.array([-1.,0.,1.])/np.sqrt(2)
ray=RayMeshIntersector(m)
hits=[]
for subset in np.array_split(q,40):
 # First shell surface above each support centerline at nominal interface height.
 f=ray.intersects_first(subset,np.tile(d,(len(subset),1)))
 k=f>=0
 n=m.face_normals[f[k]]
 base=subset[k]
 t=((m.triangles[f[k],0]-base)*n).sum(1)/(n@d)
 ok=(t>0)&(t<=.43)
 hits.append(np.c_[base[ok]+t[ok,None]*d,n[ok]])
hits=np.vstack(hits)
print('Contacts',len(hits))
p=hits[:,:3];n=hits[:,3:]
print('edge inset',min(p[:,1])+28,212-max(p[:,1]),'outboard',sum(abs(n[:,1])>.95),'top',sum(p[:,2]>-.1))
meshes=[m]
for s in cq.importers.importStep('assembly.step').val().Solids()[1:]:
 v,f=s.tessellate(.04,.1)
 meshes.append(tm.Trimesh([a.toTuple() for a in v],f))
assembly=RayMeshIntersector(tm.util.concatenate(meshes))
def visible(direction):
 front=np.sum(direction*n,axis=1)>0
 k=np.where(front)[0];dirs=direction[k]/np.linalg.norm(direction[k],axis=1)[:,None]
 hidden=assembly.intersects_any(p[k]+.02*dirs,dirs)
 mask=np.zeros(len(p),bool);mask[k[~hidden]]=True
 return mask
def stats(label,mask):
 a=p[mask];print(label,len(a),*[f(a,0).round(1) for f in (np.min,np.max)] if len(a) else [])
driver=np.zeros(len(p),bool)
for eye in [[-281.557,169.661,-25.584],[-291.762,134.307,-33.094],[-303.912,133.827,-38.596]]:
 driver|=visible(eye-p)
stats('driver',driver)
exterior=np.zeros(len(p),bool)
for angle in [-100,-75,-45,0,45,75,100]:
 for elev in (5,25,45,70):
  a,e=np.radians([angle,elev])
  v=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])@R
  exterior|=visible(np.tile(v,(len(p),1)))
stats('exterior',exterior)
for i in range(0,320,20):
 sel=(p[:,0]>=i)&(p[:,0]<i+20)
 if sel.any():print(i,sel.sum(),sum(sel&driver),sum(sel&exterior))
np.savez_compressed("support-contact.npz",p=p,n=n,driver=driver,exterior=exterior)
