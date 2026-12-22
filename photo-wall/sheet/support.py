from build import m,np,tm
q=np.load('/tmp/railother.npy')[:,:3]
mm=m.vertices[:,[0,2,1]]*[1000,-1000,1000]
q=q[((q>=mm.min(0)-12)&(q<=mm.max(0)+12)).all(1)]
dist=[]
for block in np.array_split(q,len(q)//500+1):
    if len(block):
        dist.extend(tm.proximity.closest_point_naive(tm.Trimesh(mm,m.faces,process=False),block)[1])
print('Local comparison crop candidates',len(q),'within 12 mm of sheet',sum(np.array(dist)<12))
