import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
b=Path.home()/'Documents/TurboExo scans 2026-12-18/Engine study 06/Engine points.ply'
p=np.memmap(b,'<f4','r',offset=b.open('rb').read(300).index(b'end_header\n')+11).reshape(-1,6)
O=np.array([-436.47,77.49,1476.83])
Y=np.array([.10626772,-.99024609,-.09011024])
X=np.cross(Y,[-.988,-.107,-.114]);X/=np.linalg.norm(X)
G=np.stack([X,Y,np.cross(X,Y)],axis=1)
a=(p[:,:3]-O)@G
a=a[((a>[330,196,-205])&(a<[457,360,-95])).all(1)]
print(len(a));np.savez_compressed('hardware.npz',xyz=a)
def fit(n,order,c,lo,hi,init,rad):
 x,y,z=a[:,order].T;k=(z>lo)&(z<hi)&(abs(x-init[0]-init[2]*(z-c))<rad)&(abs(y-init[1]-init[3]*(z-c))<rad)
 p=np.c_[x[k],y[k],z[k]-c]
 def err(t,q):
  v=np.r_[t[2:4],1];v/=np.linalg.norm(v);w=q-[*t[:2],0];return np.linalg.norm(np.cross(w,v),axis=1)-t[-1]
 for mask in [np.arange(len(p))%4!=0,p[:,2]<0,p[:,2]>0]:
  t=least_squares(err,init,args=(p[mask],),loss='cauchy',f_scale=.22,max_nfev=40).x
  e=np.abs(err(t,p[~mask]));print(n,len(p),t.round(3),np.percentile(e,[50,90]).round(3))
fit('stud',[0,1,2],-120,-134,-106,[440,278,.20,.07,4],6)
fit('sensor',[0,2,1],246,236,256,[356.5,-184,-.045,-.29,7],8.5)
fit('bung',[0,1,2],-149,-154,-144,[386,326,-.29,.36,12],14)
fit('straight',[0,2,1],249,241,257,[354.5,-186.9,-.03,-.34,8.8],10)
x,y,z=a.T
q=a[(x>368)&(x<396)&(y>316)&(y<344)&(z>-144)&(z<-130)]
for i in range(3):
 t=least_squares(lambda t:q[:,2]-t[0]-(q[:,0]-382)*t[1]-(q[:,1]-331)*t[2],[-135,.27,-.3],loss='cauchy',f_scale=.16)
 q=q[abs(t.fun)<.45]
print('top',len(q),t.x,np.percentile(q,[1,99],axis=0))
