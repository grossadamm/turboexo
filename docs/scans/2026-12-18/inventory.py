"""Capture or compare file hashes for published studies. Run from this directory."""
import argparse
import csv
import hashlib
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
parser.add_argument('--capture', action='store_true', help='replace the local inventory after review')
args = parser.parse_args()
root = args.root.expanduser().resolve(strict=True)
dest = Path('inventory.tsv')
skip = {'.venv', '.git', 'node_modules', '__pycache__', '.DS_Store', 'Scan records'}
files = {}
for path in sorted(root.rglob('*')):
    rel = path.relative_to(root)
    if skip.intersection(rel.parts) or path.is_symlink() or not path.is_file():
        continue
    stat = path.stat()
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(2**20), b''):
            digest.update(chunk)
    if stat.st_mtime_ns != path.stat().st_mtime_ns:
        raise RuntimeError(f'File changed while reading {rel}')
    files[str(rel)] = (str(stat.st_size), digest.hexdigest())
if not files:
    raise ValueError('No files found')
print(len(files), 'files,', sum(int(size) for size, _ in files.values()), 'bytes')
if args.capture:
    with dest.open('w', newline='') as stream:
        writer = csv.writer(stream, delimiter=chr(9), lineterminator='\n')
        writer.writerow(['path', 'bytes', 'sha256'])
        writer.writerows((name, *row) for name, row in files.items())
else:
    with dest.open(newline='') as stream:
        prior = {r['path']: (r['bytes'], r['sha256']) for r in csv.DictReader(stream, delimiter=chr(9))}
    for name in sorted(set(files) | set(prior)):
        if files.get(name) != prior.get(name):
            print('added' if name not in prior else 'missing' if name not in files else 'changed', name)
    raise SystemExit(int(files != prior))
