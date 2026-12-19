"""Recover the outer tab faces from registered Master points in vehicle mm."""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares

def unit(v):
    return v/np.linalg.norm(v)

def crop(path):
    raw = np.memmap(path,'<f4','r',offset=path.open('rb').read(512).index(b'end_header\n')+11).reshape(-1,6)
    # Master assembly 16/Source/base11.py
    y=np.array([.10626772,-.99024609,-.09011024])
    x=unit(np.cross(y,[-.988,-.107,-.114]))
    axes=np.column_stack((x,y,np.cross(x,y)))
    out=[]
    for b in np.array_split(raw,100):
        c=b[(abs(b[:,2]-1350)<440)&(abs(b[:,1]+300)<300)&(abs(b[:,0]+400)<300)]
        p=(c[:,:3]-[-436.47,77.49,1476.83])@axes
        out.append(p[((p>[-450,150,-140])&(p<[120,600,200])).all(1)])
    return np.vstack(out)

def measure(p):
    x,y,z=p.T
    result=[]
    for xc,yc,zc in [(-215.2,269,-16),(-212.5,465,-12)]:
        q=p[(abs(y-yc)<7)&(abs(z-zc)<6)&(abs(x-xc-.46*(z-zc))<.65)]
        u,v,w=q.T
        a,b,c=least_squares(lambda t:u-t[0]-t[1]*(v-yc)-t[2]*(w-zc),
                            [xc,0,.46],loss='soft_l1',f_scale=.12).x
        # Midpoints of opposing rim samples through the central part of the opening.
        def center(s,t):
            mid=[]
            for station in np.arange(-1,1.01,.2):
                r=s[abs(t-station)<.15]
                mid.append((max(r[r<0])+min(r[r>0]))/2)
            return np.median(mid)
        dy,dz=center(v-yc,w-zc),center(w-zc,v-yc)
        result.append([[a+b*dy+c*dz,yc+dy,zc+dz],unit(np.array([-1,b,c])).tolist()])
    return np.array(result)

if __name__=='__main__':
    import sys
    p=crop(Path(sys.argv[1]))
    np.save('crop.npy',p)
    np.savetxt('tabs.txt',measure(p).reshape(2,6),delimiter=',',fmt='%.8f',
               header='X,Y,Z,Nx,Ny,Nz (passenger then driver)')
