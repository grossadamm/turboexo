from pathlib import Path
import sys,os,json,numpy as np,cadquery as cq
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,str(Path('../../Master assembly 15/Source').resolve()))
from base11 import G,O
u,_,vt=np.linalg.svd(G.T);R=u@vt
assert np.linalg.det(R)>.999999
tr=gp_Trsf();tr.SetValues(*np.c_[R,-R@O].ravel().tolist())
results={}
from scipy.spatial import cKDTree
for name in ('Footwell','Curved strip'):
 a=cq.importers.importStep('../../Footwell study 11/'+name+'.step').val()
 b=cq.Shape.cast(BRepBuilderAPI_Transform(a.wrapped,tr,True).Shape())
 file=name+' vehicle.step'
 cq.exporters.export(b,file)
 c=cq.importers.importStep(file).val()
 def points(s):return np.array([v.toTuple() for v in s.Vertices()])
 error=cKDTree(points(c)).query((points(a)-O)@G)[0].max()
 results[name]=dict(max_corner_error_mm=float(error),faces=len(c.Faces()),area_mm2=c.Area())
 assert c.isValid() and len(a.Faces())==len(c.Faces()) and error<.001 and abs(a.Area()-c.Area())<.01
print(results)
Path('validation.json').write_text(json.dumps(results,indent=2))
