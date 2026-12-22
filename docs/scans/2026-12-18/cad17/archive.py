"""Package the exact checked study outside the live tree, excluding virtual environments."""
from pathlib import Path
import csv,hashlib,sys,zipfile
source=Path(sys.argv[1]).expanduser().resolve()
dest=source.with_suffix('.zip')
with Path(__file__).with_name('inventory.tsv').open() as stream:
 rows=list(csv.reader(stream,delimiter='\t'))[1:]
with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as output:
 for name,size,digest in rows:
  output.write(source/name,source.name+'/'+name)
 output.write(Path(__file__).with_name('inventory.tsv'),source.name+'/inventory.tsv')
with zipfile.ZipFile(dest) as z:
 for name,size,digest in rows:
  sha=hashlib.sha256()
  with z.open(source.name+'/'+name) as stream:
   for b in iter(lambda:stream.read(2**20),b''):sha.update(b)
  if sha.hexdigest()!=digest:raise ValueError(name)
print(dest,dest.stat().st_size,'verified',len(rows))
