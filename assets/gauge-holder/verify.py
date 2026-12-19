"""Check observed static scan samples against the generated holder."""
import igl, trimesh, sys
from frame import *
p=local(np.load(sys.argv[1]))
m=trimesh.load('holder.stl')
q=p[((p>m.bounds[0]-12)&(p<m.bounds[1]+12)).all(1)]
d=igl.signed_distance(q,m.vertices,m.faces,igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
print(len(q),'samples, minimum signed distance',d.min(),q[d.argmin()])
for region in [q[:,1]<15,q[:,1]>170,(q[:,1]>=15)&(q[:,1]<=170)]:
    for cut in [-.5,0,2]:
        a=q[region&(d<cut)]
        if len(a):print(cut,len(a),a.min(0),a.max(0))
assert d.min()>0
# Display-local axes from 3e76121 upper_mount_revision/inputs/display_pose.json.
u,_,vt=np.linalg.svd([[.006708,-.461266,-.887237],[-.999912,.007029,-.011214],[.011409,.887234,-.461178]])
display=(p-[110.3087,91.985,-54.5123])@(u@vt)
inside=((display>[-92,-56,-22])&(display<[92,56,3])).all(1)
print('Samples inside padded display box',inside.sum())
assert not inside.any()
