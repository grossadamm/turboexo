import numpy as np,cadquery as cq,json,base64
from pathlib import Path
h=Path('../CAD study 17/hardware')
q=np.load(h/'hardware.npz')['xyz']
print(q.min(0),q.max(0))
parts=[]
for f in sorted(h.glob('*.step')):
 s=cq.importers.importStep(str(f)).val()
 v,t=s.tessellate(.05,.12)
 parts.append([f.stem,int('inferred' in f.stem.lower()),np.round([p.toTuple() for p in v],3).tolist(),t])
print(sum(len(a[3]) for a in parts))
Path('data').write_text('const models='+json.dumps(parts,separators=(',',':'))+';const raw=new Int16Array(Uint8Array.from(atob("'+base64.b64encode(np.round((q-[395,280,-155])*100).astype('<i2').tobytes()).decode()+'"),c=>c.charCodeAt(0)).buffer);')
templates = Path(__file__).resolve().parent
Path('Inspect.html').write_bytes((templates/'top').read_bytes()+Path('data').read_bytes()+(templates/'tail').read_bytes())
