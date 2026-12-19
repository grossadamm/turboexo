"""Combine the registered individual CAD features without changing their placement."""
from pathlib import Path
import cadquery as cq, json, csv, os
import numpy as np
os.chdir(Path(__file__).resolve().parent)
out=Path('Assembly');out.mkdir(exist_ok=True)
rows=[r for r in csv.DictReader(open('Register.csv')) if r['revision']=='17']
log={}
for tier in ['measured','fit','inferred']:
 parts=[r for r in rows if r['classification']==tier]
 shapes=[cq.importers.importStep(r['source']).val() for r in parts]
 combined=cq.Compound.makeCompound(shapes)
 path=out/(tier+'.step')
 cq.exporters.export(combined,str(path))
 back=cq.importers.importStep(str(path)).val()
 def props(shape):
  b=shape.BoundingBox()
  return [len(shape.Faces()),len(shape.Edges()),len(shape.Solids())],[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
 a,b=props(combined);c,d=props(back)
 print(tier,len(parts),a,c,np.max(np.abs(np.subtract(b,d))),flush=True)
 assert back.isValid() and a==c and np.allclose(b,d,atol=.01,rtol=0)
 log[tier]=dict(files=[r['source'] for r in parts],faces_edges_solids=a,bounds_mm=d)
(out/'check.json').write_text(json.dumps(log,indent=2))
