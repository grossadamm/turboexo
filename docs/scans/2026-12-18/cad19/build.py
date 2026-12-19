"""Compile an inspection copy using the Master 19 and revised exhaust data."""
import json,os,csv,hashlib,subprocess,shutil,re
import numpy as np
from pathlib import Path
import cadquery as cq
s=Path(__file__).resolve().parent
os.chdir(s)
m=s.parent/'Master assembly 19'
v=s/'viewer'
names=['dash','pipes','hardware','running','body','engine','footwell','floor']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
meta=json.loads((m/'Layers.json').read_text())
data={'models':[],'lines':{}}
rows=[]
for folder in names:
 d=Path(folder)
 if (d/'lines.json').exists():
  lines=json.loads((d/'lines.json').read_text())
  for obj in lines:
   pts=np.asarray(obj['points'])
   assert pts.ndim==2 and pts.shape[1]==3 and np.isfinite(pts).all() and len(pts)>1 and obj['tier'] in ('fit','measured','inferred'),obj['name']
  data['lines'][folder]=lines
 for f in sorted(d.rglob('*')):
  if f.suffix.lower() not in ('.step','.stp'):continue
  shape=cq.importers.importStep(str(f)).val()
  assert shape.isValid() and len(shape.Edges()),f
  tier='inferred' if re.search('trial|base patches|continuity|infer|hypoth|nominal|envelope|estimate|fill|guide|assum|projection',f.stem,re.I) else 'fit'
  if f.parent.name in ('measured','fit','inferred'):tier=f.parent.name
  if folder=='floor' or f.stem in ('Engine references','pipe_references','Driver suspension curves'):tier='mixed'
  entry=dict(path=str(f),label=folder+' / '+f.stem,tier=tier)
  if shape.Faces():
   pts,faces=shape.tessellate(.1,.15)
   p=np.array([a.toTuple() for a in pts]);assert np.isfinite(p).all() and np.abs(p).max()<4000,f
   entry.update(v=(p[:,[0,2,1]]*[.001,.001,-.001]).round(7).flatten().tolist(),f=np.asarray(faces).flatten().tolist())
  data['models'].append(entry)
  rows.append(['17',folder,f.stem,tier,str(f),len(shape.Faces()),'','',str(d/'README.md'),sha(f)])
from integrate import integrate
import gzip,base64
integrate(m,data['models'])
meta,hardware,near=integrate(m,data['models'],True)
digest=sha('Layers.json')
rows=[['19-master',e['group'],name,e['tier'],e['source'],e['faces'],e['median_mm'],e['p90_mm'],'Layers.json',digest] for name,e in meta.items()]+rows
metrics={
'Plug face reference':'face median 0.052 / independent refit offset 0.050',
**{name:'gated radial median %.3f / P90 %.3f'%tuple(item['median_p90_mm']) for name,item in json.loads(Path('hardware/validation.json').read_text()).items() if 'median_p90_mm' in item},
'Head references':'local face P95 0.159–0.205 / center plane max 0.293',
'charge_pipe_0':'fitted center smoothing max shift 1.39',
'charge_pipe_1':'fitted center smoothing max shift 0.97',
'intake_elbow':'mouth span 54.39–58.31',
'intake_trial_225':'trial radial gap to charge vertices −7.45',
'intake_trial_250':'trial radial gap to charge vertices −10.37',
'Upper arm visible bands':'raw return distance P95 0.239–0.892',
'Driver sleeve patches':'holdout P90 rear 0.353 / front 0.477',
'Driver spring fitted segment':'holdout P90 0.67',
'Nose exterior':'X absolute P95 0.413–1.707 / max 13.609',
'Footwell measured-fit':'outer panel supported holdout normal P95 0.190',
'Footwell base patches':'untrimmed extrapolations for editing only',
}
for row in rows:row.append(metrics.get(row[2],'') if row[0]=='17' else '')
with open('Register.csv','w') as h:
 w=csv.writer(h);w.writerow(['revision','group','name','classification','source','triangles_or_step_faces','master_median_mm','master_p90_mm','evidence','sha256_of_catalog_or_step','selected_checks_mm']);w.writerows(rows)
app=(m/'Source/app.js').read_text().replace('window.onresize=size;', (v/'hardware.js').read_text()+(v/'tools.js').read_text()+'\nwindow.onresize=size;')
app=app.replace("$('#loading').remove();","init17();installHardware();$('#loading').remove();").replace(" updateHot();if(mode", " updateHot();filter17();if(mode")
assert 'filter17();if(mode' in app
app=app.replace("if(!scan)return;", "if(!scan)return;if(enabled.has('SeatVBandInferredEnvelope'))enabled.delete('HotSideClamp');").replace('function exclude(n){', "function exclude(n){if(n==='HotSideClamp')enabled.delete('SeatVBandInferredEnvelope');")
app=re.sub(r'"Hardware": \[[^\]]*\]', '"Hardware": '+json.dumps(hardware),app,count=1)
app=app.replace("if(mode==='Points'&&pose==='Body')", """if(pose==='Hardware'&&mode==='Parts')$('#note').textContent='Exhaust fittings · teal fits / amber estimates · 270,822 local returns available'
 if(mode==='Points'&&pose==='Body')""")
(v/'app.js').write_text(app)
modules=m/'Build/node_modules'
subprocess.run([str(modules/'.bin/esbuild'),'viewer/app.js','--bundle','--minify','--outfile=viewer/bundle.js'],env=dict(os.environ,NODE_PATH=str(modules)),check=True)
template=(m/'Source/view.html').read_text().replace('Master 19','CAD 19').replace('Master assembly 19','CAD inspection 19')
template=template.replace('<details id="connections"','<details id="connections"').replace('<summary>Connections and hardware</summary>','<summary>Connections and hardware</summary>'+(v/'hardware.html').read_text()+(v/'controls.html').read_text())
template=template.replace('<button id="panel"', '<button id="quickHardware" style="pointer-events:auto">Exhaust detail</button><button id="panel"')
assert 'id="quickHardware"' in template and 'id="cad"' in template
payload=base64.b64encode(gzip.compress(Path('viewer/all.glb').read_bytes(),compresslevel=2,mtime=0))
before,after=template.split('PAYLOAD')
after=after.replace('CROPJSON',(v/'cloud.json').read_text()).replace('ROUTEJSON',(m/'Build/master19/route.json').read_text()).replace('METADATA',json.dumps(meta)).replace('DISTDATA',near)
with open('Inspect.tmp','wb') as h:
 h.write(before.encode());h.write(payload);h.write(after.split('BUNDLE')[0].encode());h.write(b'const cadData=');h.write(json.dumps(data,separators=(',',':'),allow_nan=False).encode());h.write(b';\n');h.write((v/'bundle.js').read_bytes());h.write(after.split('BUNDLE')[1].encode())
Path('Inspect.tmp').replace('Inspect.html')
Path('viewer/all.glb').unlink()
print(len(meta),'master layers',len(data['models']),'STEP files', {k:len(a) for k,a in data['lines'].items()})
