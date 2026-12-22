import numpy as np
from scipy.optimize import least_squares
from pathlib import Path
a=np.load(Path(__file__).with_name('hardware.npz'))['xyz']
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
