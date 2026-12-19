import numpy as np
from scipy.optimize import least_squares
c=np.load('downraw.npy',mmap_mode='r');x,y,z=c[:,:3].T
c=c[(x>440)&(x<560)&(y>245)&(y<395)&(z>-270)&(z<-90)]
D=np.array([.9795,.0149,-.2009]);D/=np.linalg.norm(D);U=np.cross([0,0,1],D);U/=np.linalg.norm(U);V=np.cross(D,U);A=np.array([504,320,-153]);B=np.stack([D,U,V]);s,u,h=((c[:,:3]-A)@B.T).T
if __name__=='__main__':
 for lo,hi in [(-60,-30),(-30,0),(0,30),(30,60),(-60,60)]:
  for low,high in [(-20,15),(15,60),(-65,-20)]:
   k=(u>=lo)&(u<hi)&(h>low)&(h<high)&((c[:,3:]@D)<-.7)&(s>-12)&(s<20)
   if not k.any():continue
   xx=np.arange(-12,20.25,.25);counts=np.histogram(s[k],xx)[0];i=counts.argsort()[-5:][::-1]
   print(lo,hi,low,high,sorted(zip((xx[i]+.125).tolist(),counts[i].tolist())))
 for i in [0,3,5,6,7,8,10,12,15,20]:
  k=(abs(s-i)<1)&((c[:,3:]@D)<-.7)&(h>-25)&(h<64)&(abs(u)<65)
  if k.sum()>20:print('normal',i,k.sum(),np.median(c[k,3:],axis=0))
