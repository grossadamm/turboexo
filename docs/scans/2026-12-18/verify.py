"""Check the Study 11 and 15 handoff against the published Master 15 files."""
import base64
import csv
import gzip
import io
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

root = Path(sys.argv[1]).expanduser()
master = root / 'Master assembly 15'
layers = json.loads((master / 'Layers.json').read_text())
origin = np.array([-436.47, 77.49, 1476.83])
y = np.array([.10626772, -.99024609, -.09011024])
x = np.cross(y, [-.988, -.107, -.114])
x /= np.linalg.norm(x)
basis = np.stack([x, y, np.cross(x, y)], axis=1)

sources = {
    'Supported': 'Supported', 'Inferred': 'Inferred', 'Heel': 'Heel',
    'HeelUpright': 'Upright', 'HeelInferred': 'Heel inferred',
    'CurvedStrip': 'Curved strip', 'Pedals': 'Pedals',
    'WallOuterpanel': 'Outer panel', 'WallDiagonal': 'Diagonal',
    'WallRaiseddetail': 'Raised detail', 'WallRoundmember': 'Round member',
    'WallStem': 'Stem', 'WallAngled': 'Angled', 'WallPanelinfill': 'Panel infill',
    'BodyScan': 'Body surface mm', 'VehicleScan': 'Vehicle',
}


def source(node):
    if node == 'VehicleScan':
        return root / 'Vehicle.ply'
    if node == 'BodyScan':
        return root / 'Body scan 01/Body surface mm.ply'
    study = 15 if node.startswith('Wall') else 11
    return root / f'Footwell study {study}' / (sources[node] + '.ply')


def check_scene(name):
    if name == 'Inspect.html':
        data = (master / name).read_bytes().split(b'id="data">', 1)[1].split(b'</script>', 1)[0]
        stream = io.BytesIO(gzip.decompress(base64.b64decode(data, validate=True)))
        del data
    else:
        stream = master / name
    scene = trimesh.load(stream, file_type='glb', force='scene', process=False)
    nodes = set(scene.graph.nodes_geometry)
    if name == 'Inspect.html' and nodes != set(layers) | {'VehicleScan'}:
        raise ValueError(f'Layer mismatch {nodes ^ (set(layers) | {"VehicleScan"})}')
    print(name, len(nodes), 'mesh nodes', flush=True)
    for node in sources:
        excluded = (name != 'Inspect.html' and node == 'WallPanelinfill') or (
            name == 'Reconstructions.glb' and node in ('VehicleScan', 'BodyScan'))
        if (node in nodes) == excluded:
            raise ValueError(f'Unexpected inclusion or omission of {node} in {name}')
        if excluded:
            continue
        transform, key = scene.graph[node]
        actual = scene.geometry[key]
        expected = trimesh.load(source(node), process=False)
        if not np.array_equal(expected.faces, actual.faces):
            raise ValueError(f'{node} triangle indices changed')
        if node in layers and len(expected.faces) != layers[node]['faces']:
            raise ValueError(f'{node} metadata mismatch')
        xyz = ((expected.vertices - origin) @ basis)[:, [0, 2, 1]] * [1, 1, -1]
        dist = np.linalg.norm(trimesh.transform_points(actual.vertices, transform) * 1000 - xyz, axis=1)
        if not np.isfinite(dist).all() or dist.max() > .001:
            raise ValueError(f'{node} moved by {dist.max()} mm')
        yield [name, node, source(node).relative_to(root), len(expected.faces), f'{dist.max():.7f}']


if layers['WallPanelinfill']['tier'] != 'Inference':
    raise ValueError('Panel infill lost its inference label')
results = []
for product in ('Master.glb', 'Reconstructions.glb', 'Inspect.html'):
    results.extend(check_scene(product))
with open('geometry.tsv', 'w', newline='') as out:
    writer = csv.writer(out, delimiter=chr(9), lineterminator='\n')
    writer.writerow(['product', 'node', 'source', 'faces', 'max_export_difference_mm'])
    writer.writerows(results)
print(len(results), 'matches. Maximum export difference (mm)', max(float(row[-1]) for row in results))

# The alternative viewer can change its controls without changing the model.
def payload(path):
    return path.read_bytes().split(b'id="data">', 1)[1].split(b'</script>', 1)[0]


wrx = root / 'Master WRX'
if (wrx / 'Inspect.html').exists():
    if payload(wrx / 'Inspect.html') != payload(master / 'Inspect.html'):
        raise ValueError('WRX viewer has a different embedded scene. Review independently.')
    print('WRX and Master 15 embedded scenes match')
