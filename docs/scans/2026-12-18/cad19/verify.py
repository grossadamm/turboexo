"""Audit embedded master bytes, STEP register and evidence switches."""
import csv,json,hashlib,os,re
from pathlib import Path
from collections import Counter
os.chdir(Path(__file__).resolve().parent)
import gzip,base64,struct,numpy as np
m=Path('../Master assembly 19')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def html(p):return gzip.decompress(base64.b64decode(p.read_bytes().split(b'id="data">')[1].split(b'</script>')[0]))
def glb(data):
 length=struct.unpack_from('<I',data,12)[0]
 h=json.loads(data[20:20+length])
 return h,memoryview(data)[28+length:]
def check(a,b):
 h,buf=glb(a);new,added=glb(b)
 assert buf==added[:len(buf)]
 for i,item in enumerate(h['nodes']):
  if item['name'].startswith('Seat'):continue
  assert item==new['nodes'][i]
  if 'mesh' in item:assert h['meshes'][item['mesh']]==new['meshes'][item['mesh']]
 for k in ('bufferViews','accessors'):assert h[k]==new[k][:len(h[k])]
 names={n['name'] for n in new['nodes'] if 'mesh' in n}
 assert len([n for n in names if n.startswith('Seat')])==(12 if len(names)>150 else 11)
 print(len(names),'active meshes, unchanged non-hardware nodes and original buffer')
 return names
master=check((m/'Master.glb').read_bytes(),Path('Master.glb').read_bytes())
full=check(html(m/'Inspect.html'),html(Path('Inspect.html')))
assert master<=full and full==set(json.load(open('Layers.json')))|{'VehicleScan'}
cloud=json.load(open('viewer/cloud.json'))['Hardware']
p=np.frombuffer(gzip.decompress(base64.b64decode(cloud['data'])),'<i2').reshape(-1,3)/50+cloud['center']
q=np.load('hardware/hardware.npz')['xyz']
assert len(q)==270822 and np.max(abs(p[:,[0,2,1]]*[1,-1,1]-q))<.01001
print('270822 installed scan samples, maximum quantization 0.01 mm per axis')
r=list(csv.DictReader(open('Register.csv')))
src={x['source']:x for x in r if x['revision']=='17'}
for f,row in src.items():
 assert sha(f)==row['sha256_of_catalog_or_step'] and Path(row['evidence']).exists()
manifest=json.load(open('Assembly/check.json'))
for tier,part in manifest.items():
 assert sorted(part['files'])==sorted(f for f,row in src.items() if row['classification']==tier)
meta=json.load(open('Layers.json'))
assert len(r)==len(meta)+len(src)
lines=[x for f in Path('.').glob('*/lines.json') for x in json.load(open(f))]

print(len(meta),'master layers',len(src),'STEP files',Counter(x['classification'] for x in src.values()))
print(len(lines),'reference curves',Counter(x['tier'] for x in lines))
print('Assembly membership, register hashes and evidence links verified')
