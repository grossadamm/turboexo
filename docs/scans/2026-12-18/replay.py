"""Reproduce Study 15 in a new directory from saved arrays and fitted coefficients."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

import numpy as np
import trimesh

root = Path(sys.argv[1]).expanduser().resolve(strict=True)
work = Path(sys.argv[2]).expanduser().resolve()
work.mkdir(parents=True, exist_ok=False)
old = root / 'Footwell study 11'
study = root / 'Footwell study 15'
saved = study / 'source'
draft = work / 'Documents/TurboExo scans 2026-12-18'
new = draft / study.name
new.mkdir(parents=True)
(draft / old.name).symlink_to(old, target_is_directory=True)
for path in ('v.npy', 't.npy', 'study08', 'heel11'):
    (work / path).symlink_to(old / 'source' / path)
shutil.copytree(saved / 'foot15', work / 'foot15')
(work / 'pad15').symlink_to(saved / 'pad15', target_is_directory=True)
(work / 'coords.py').write_text('''from pathlib import Path
import numpy as np
file=Path.home()/'Documents/TurboExo scans 2026-12-18/Aligned points.ply'
O=np.array([-436.47,77.49,1476.83])
Y=np.array([.10626772,-.99024609,-.09011024])
X=np.cross(Y,[-.988,-.107,-.114])
X/=np.linalg.norm(X)
G=np.stack([X,Y,np.cross(X,Y)],axis=1)
v=np.load('v.npy', mmap_mode='r')
t=np.load('t.npy', mmap_mode='r')
''')
script = (saved / 'adjacent15/recover.py').read_text()
(work / 'recover.py').write_text(script.replace("Path('/tmp/revo18')", "Path.cwd()"))
env = dict(os.environ, HOME=str(work), PYTHONPATH=str(work))


def run(path):
    subprocess.run([sys.executable, path], cwd=work, env=env, check=True)


run('foot15/surface.py')
run('foot15/brace.py')
run('recover.py')
for arc, label in [('238-246', 'Stem'), ('334-355', 'Angled')]:
    shutil.copyfile(work / f'Heel occluder {arc}.ply', new / f'{label}.ply')
run('foot15/view.py')
for original in sorted(study.glob('*.ply')):
    a, b = [trimesh.load(path, process=False) for path in (original, new / original.name)]
    if not np.array_equal(a.faces, b.faces) or not np.array_equal(a.vertices, b.vertices):
        raise ValueError(f'Geometry mismatch in {original.name}')
    print('Exact mesh match', original.name)
