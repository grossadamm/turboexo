"""Check the full-width face against the matching assembly and scan crop."""
import sys
import igl
import trimesh
import numpy as np
from build import read
from fullface import axes
from frame import local

face=read('fascia')
holder=read('holder')
# One planar face must run all the way across the visible width.
front=max(face.Faces(),key=lambda f:f.Area())
assert front.geomType()=='PLANE' and front.BoundingBox().ylen>232.99
assert front.BoundingBox().zlen>104.99 and len(front.innerWires())==5
assert np.allclose(front.normalAt().toTuple(),axes[:,2])
for i,obj in enumerate(read('assembly').Solids()):
    if i!=4:
        assert face.intersect(obj).Volume()<.001, i
for distance in [0,.5,1,2,4,6,10,15,25,40]:
    assert holder.intersect(face.translate(tuple(distance*axes[:,2]))).Volume()<.001
mesh=trimesh.load('fascia.stl')
p=local(np.load(sys.argv[1]))
q=p[((p>mesh.bounds[0]-15)&(p<mesh.bounds[1]+15)).all(1)]
d=igl.signed_distance(q,mesh.vertices,mesh.faces,igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[0]
print(len(q),'samples, minimum signed distance',d.min())
assert d.min()>0
