import base64,csv,gzip,json,struct
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
def integrate(root,models,full=False):
 import io
 src=root/'Build/master19'
 meta=json.loads((root/'Layers.json').read_text())
 old=[k for k,v in meta.items() if v['group']=='Exhaust hardware']
 assert len(old)==11
 near=bytearray((src/'dist.bin').read_bytes())
 if full:
  raw=(root/'Inspect.html').read_bytes().split(b'id="data">')[1].split(b'</script>')[0]
  stream=io.BytesIO(gzip.decompress(base64.b64decode(raw)))
 else:stream=(root/'Master.glb').open('rb')
 with stream as f:
  magic,version,size,length,kind=struct.unpack('<4s4I',f.read(20))
  doc=json.loads(f.read(length))
  n,typ=struct.unpack('<II',f.read(8))
  buf=bytearray(f.read(n))
 assert len(buf)==n and len(doc['buffers'])==1
 nodes=[i for i,v in enumerate(doc['nodes']) if v.get('name') in old]
 assert len(nodes)==len(old)
 for k in old:del meta[k]
 def acc(data,scalar,target,shape):
  off=len(buf);buf.extend(data.tobytes())
  doc['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=data.nbytes,target=target))
  doc['accessors'].append(dict(bufferView=len(doc['bufferViews'])-1,componentType=scalar,type=shape,count=len(data),min=np.atleast_1d(data.min(0)).tolist(),max=np.atleast_1d(data.max(0)).tolist()))
  return len(doc['accessors'])-1
 q=np.load('hardware/hardware.npz')['xyz'];tree=cKDTree(q)
 hardware=[]
 for j,obj in enumerate(x for x in models if x['path'].startswith('hardware/')):
  label=Path(obj['path']).stem
  name='Seat'+('Bung' if label=='Plug bung' else ''.join(label.replace('-',' ').title().split()))
  if not full and name=='SeatVBandInferredEnvelope':continue
  hardware.append(name)
  xyz=np.array(obj['v'],dtype='<f4').reshape(-1,3)
  faces=np.array(obj['f'],dtype='<u4')
  distances=tree.query(xyz[:,[0,2,1]]*[1000,-1000,1000])[0]
  fit=obj['tier']=='fit'
  color='3de2ce' if fit else 'f0a94c'
  meta[name]=dict(label=label,group='Exhaust hardware',tier='Fit' if fit else 'Inference',color=color,source=obj['path'],faces=len(faces)//3,vertices=len(xyz),offset=len(near),median_mm=round(float(np.median(distances)),3),p90_mm=round(float(np.percentile(distances,90)),3))
  near.extend(np.clip(np.rint(distances*10),0,255).astype('u1').tobytes())
  if j<len(nodes):
   node=doc['nodes'][nodes[j]];idx=node['mesh']
   assert set(node)=={'name','mesh'}
   node['name']=name
  else:
   idx=len(doc['meshes']);doc['meshes'].append({})
   doc['scenes'][0]['nodes'].append(len(doc['nodes']));doc['nodes'].append(dict(name=name,mesh=idx))
  doc.setdefault('materials',[]).append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[(v/255)**2.2 for v in bytes.fromhex(color)]+[1],metallicFactor=.1,roughnessFactor=.65)))
  doc['meshes'][idx]=dict(name=name,primitives=[dict(attributes=dict(POSITION=acc(xyz,5126,34962,'VEC3')),indices=acc(faces,5125,34963,'SCALAR'),material=len(doc['materials'])-1)])
 assert len(hardware)==(12 if full else 11)
 doc['buffers'][0]['byteLength']=len(buf)
 js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 with open('viewer/all.glb' if full else 'Master.glb','wb') as f:
  f.write(struct.pack('<4s4I',magic,version,28+len(js)+len(buf),len(js),kind));f.write(js);f.write(struct.pack('<II',len(buf),typ));f.write(buf)
 if not full:return
 Path('Layers.json').write_text(json.dumps(meta,indent=2))
 with open('Layers.csv','w') as f:
  w=csv.writer(f);w.writerow(['node',*next(iter(meta.values()))]);w.writerows([k,*v.values()] for k,v in meta.items())
 cloud=json.loads((src/'cloud.json').read_text())
 center=[395,-155,-280]
 points=np.rint((q[:,[0,2,1]]*[1,1,-1]-center)*50).astype('<i2')
 enc=lambda b:base64.b64encode(b).decode()
 cloud['Hardware']=dict(center=center,count=len(q),data=enc(gzip.compress(points.tobytes(),mtime=0)))
 Path('viewer/cloud.json').write_text(json.dumps(cloud))
 return meta,hardware,enc(near)
