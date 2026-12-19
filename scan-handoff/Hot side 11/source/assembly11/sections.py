import numpy as np
from PIL import Image,ImageDraw
d=np.array([.9795,.0149,-.2009]);d/=np.linalg.norm(d);e=np.cross([0,0,1],d);e/=np.linalg.norm(e);f=np.cross(d,e);basis=np.array([d,e,f]);o=np.array([597.22,328.63,-228.01])
if __name__=='__main__':
 a=np.load('downraw.npy',mmap_mode='r');x,y,z=a[:,:3].T
 p=(a[(x>430)&(x<730)&(y>203)&(y<458)&(z>-380)&(z<-85),:3]-o)@basis.T
 l,u,h=p.T;r=np.hypot(u,h)
 im=Image.new('RGB',(1080,720))
 for i,(x,y,k) in enumerate([(l,r,(h>0)&(abs(u)<45)),(l,r,(u>0)&(abs(h)<45)),(l,h,abs(u)<20),(l,u,abs(h)<20)]):
  m=np.histogram2d(y[k],x[k],bins=(360,540),range=[(-90 if i>1 else 0,90 if i>1 else 180),(-150,120)])[0][::-1]
  pix=np.stack([np.clip(65*np.log1p(m),0,255)]*3,2).astype('uint8');pix[::40,:,1:]=np.maximum(pix[::40,:,1:],65);pix[:,20::40,1:]=np.maximum(pix[:,20::40,1:],65)
  box=Image.fromarray(pix);draw=ImageDraw.Draw(box)
  for xx in range(-140,120,20):draw.text(((xx+150)*2,0),str(xx))
  for yy in range(20,350,40):draw.text((0,yy-20),str((180 if i<2 else 90)-(yy-20)//2))
  im.paste(box,(i%2*540,i//2*360))
 im.save('assembly11/sections.png')
