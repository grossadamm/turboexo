"""Run alongside the original PhotoCorridor and revised corner exports."""
from pathlib import Path
import numpy as np
import trimesh as tm
from scipy.spatial import Delaunay

out = Path(__file__).resolve().parent
root = out.parent
rail = tm.load(root/'revised/RailCorner.glb', process=False).geometry['InferredRailRevised']
wall = tm.load(root/'PhotoCorridor.glb', process=False).geometry['GreenSheet']
a, b, c, d = rail.vertices[12::15]
edge = wall.vertices[::2]
assert np.array_equal(a,edge[0])
# Parameterize the strip by height and horizontal fraction. Carry the slight
# change of direction at the lower miter progressively less toward the top.
k = (b[2]-a[2])/(c[2]-a[2])
h = (edge[:,1]-a[1])/(edge[-1,1]-a[1])
assert 0 < k < 1 and np.all(np.diff(h)>0)
uv = [[0,0],[k,0],[1,0],[1,1]] + [[0,t] for t in h[:0:-1]]
vertices = [a,b,c,d,*edge[:0:-1]]
for t in np.arange(1,12)/12:
    left = (1-t)*c+t*d
    right = np.array([np.interp(t,h,x) for x in edge.T])
    for s in np.arange(1,16)/16:
        bow = (b-((1-k)*a+k*c))*min(s/k,(1-s)/(1-k))
        vertices.append((1-s)*right+s*left+(1-t)*bow)
        uv.append([s,t])
faces = Delaunay(uv).simplices
mesh = tm.Trimesh(vertices,faces,process=False)
if mesh.face_normals[:,0].mean()<0:
    mesh.invert()
mesh.visual.vertex_colors = [69,109,66,255]
scene = tm.Scene()
name = 'InferredRailSheet'
scene.add_geometry(mesh,node_name=name,geom_name=name)
scene.export(out/'RailSheet.glb')
m = tm.load(out/'RailSheet.glb',process=False).geometry[name]
def border(obj):
    ids = obj.edges_unique[np.bincount(obj.edges_unique_inverse)==1]
    return {tuple(sorted(map(tuple,e))) for e in obj.vertices[ids]}
seam = border(m)
# The rail edges are shared by two tube faces already.
tube_edges = {tuple(sorted(map(tuple,e))) for e in rail.vertices[rail.edges_unique]}
assert len(seam & tube_edges)==3 and len(seam & border(wall))==80
assert seam - tube_edges - border(wall)=={tuple(sorted((tuple(d),tuple(edge[-1]))))}
assert m.body_count==1 and m.euler_number==1 and m.is_winding_consistent
assert m.area_faces.min()>0 and m.face_normals[:,0].min()>0
print('Exported sheet, triangles',len(m.faces),'area mm²',round(m.area*1e6))
print('80 exact panel edges, 3 exact rail edges, 1 free top crop')
print('Minimum forward normal component',m.face_normals[:,0].min())
print('Corners in vehicle mm',m.vertices[:5,[0,2,1]]*[1000,-1000,1000])
