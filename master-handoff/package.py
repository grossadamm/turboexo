from pathlib import Path
import hashlib,json,base64,re,zipfile,os
root=Path(__file__).resolve().parent.parent
dest=root/'master-handoff'
html=(root/'photo-wall/Inspect.html').read_text()
cameras=json.loads(html.split('const photos=',1)[1].split('</script>',1)[0])
for name,cam in cameras.items():
 image=base64.b64decode(cam.pop('url').split(',')[1])
 cam['photo']='IMG_'+name+'.jpg'
 cam['sha256']=hashlib.sha256(image).hexdigest()
 assert cam['sha256']==hashlib.sha256((Path.home()/'Documents/TurboExo-work-2026-12-18/photos/received-2026-12-18'/cam['photo']).read_bytes()).hexdigest()
(dest/'Cameras.json').write_text(json.dumps(cameras,indent=2))
files=[p for d in ('flex-wall','photo-wall','wall-study','exhaust-detail','master-handoff') for p in (root/d).iterdir() if p.is_file() and p.suffix not in ('.zip','.sha256')]
def sha(b):return hashlib.sha256(b).hexdigest()
out=dest/'TurboExo-exhaust-walls.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 manifest=''
 for p in sorted(files):
  b=p.read_bytes()
  key=str(p.relative_to(root))
  z.writestr(key,b)
  manifest+=sha(b)+'  '+key+'\n'
 z.writestr('SHA256SUMS',manifest)
with zipfile.ZipFile(out) as z:
 for line in z.read('SHA256SUMS').decode().splitlines():
  h,k=line.split('  ',1)
  assert sha(z.read(k))==h
print(out,len(files),out.stat().st_size,sha(out.read_bytes()))
(dest/'archive.sha256').write_text(sha(out.read_bytes())+'  '+out.name+'\n')
