"""Audit embedded master bytes, STEP register and evidence switches."""
import csv,json,hashlib,os,re
from pathlib import Path
from collections import Counter
os.chdir(Path(__file__).resolve().parent)
m=Path('../Master assembly 17')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def payload(p):
 b=p.read_bytes()
 start=b.index(b'<script type="application/octet-stream" id="data">')
 end=b.index(b'";</script><script>',start)
 return hashlib.sha256(memoryview(b)[start:end]).hexdigest(),end-start
a=payload(m/'Inspect.html')
assert a==payload(Path('Inspect.html'))
assert sha('Layers.json')==sha(m/'Layers.json')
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
print('Master payload matches byte for byte',a)
print(len(meta),'master layers',len(src),'STEP files',Counter(x['classification'] for x in src.values()))
print(len(lines),'reference curves',Counter(x['tier'] for x in lines))
print('Assembly membership, register hashes and evidence links verified')
