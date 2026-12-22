import csv
from pathlib import Path

import cv2
import mapbox_earcut
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import LinearRing, Polygon

from coords import G, O

OUT = Path('flange11')
DOC = Path.home() / 'Documents/TurboExo scans 2026-12-18/WRX study 09'
A = np.array([504., 320., -153.])

def unit(v):
    return np.asarray(v) / np.linalg.norm(v)

D = unit([.9795, .0149, -.2009])
U = unit(np.cross([0., 0., 1.], D))
V = np.cross(D, U)
plane = np.stack([U, V])
bend_pt = np.array([413.377, 321.639, -183.899])
bend_d = unit([-1., -.0822525, .077777])
seat, exit_face = 18.5, 6.5
n = 96
theta = np.arange(n) * 2 * np.pi / n
directions = np.column_stack((np.cos(theta), np.sin(theta)))

with (DOC / 'Datums.csv').open() as datum_file:
    holes = {int(r['id']): [float(r['U_mm']), float(r['V_mm'])]
             for r in csv.DictReader(datum_file) if r['kind'] != 'WRX_FIT'}

src = cv2.imread('wrx09/source.png', 0)[:300, :450]
contours, _ = cv2.findContours((src > 100).astype('uint8'), cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
outline, aperture = sorted(contours, key=cv2.contourArea, reverse=True)[:2]
a = np.array([[285., 238.], [363., 137.], [256., 51.]])
p = np.array([holes[i] for i in [4, 3, 2]])
a_centered, p_centered = a - a.mean(0), p - p.mean(0)
l, w, r = np.linalg.svd(a_centered.T @ p_centered)
similarity = (l @ r) * w.sum() / (a_centered ** 2).sum()

def fit_contour(contour):
    smoothed = gaussian_filter1d(contour[:, 0, :].astype(float), 2.1, axis=0, mode='wrap')
    return (smoothed - a.mean(0)) @ similarity + p.mean(0)

plate = Polygon(fit_contour(outline)).simplify(.12).exterior.coords[:-1]
opening = fit_contour(aperture)
bore = np.array([2., -36.])

def radial_profile(points):
    offsets = points - bore
    angles = np.mod(np.arctan2(offsets[:, 1], offsets[:, 0]), 2 * np.pi)
    return np.interp(theta, angles, np.linalg.norm(offsets, axis=1), period=2*np.pi)

opening_r = radial_profile(opening)
neck_r = opening_r + 2.0
fasteners = [np.asarray(center) + 6.5 * directions[::3] for center in holes.values()]
plate = np.array(plate)
plate_with_holes = Polygon(plate, fasteners + [bore + neck_r[:, None] * directions])
assert plate_with_holes.is_valid
print('minimum radial land around fasteners', [round(LinearRing(hole).distance(LinearRing(plate)), 2) for hole in fasteners])
print('minimum fastener clearance from neck outline', [round(LinearRing(hole).distance(LinearRing(bore + neck_r[:, None] * directions)), 2) for hole in fasteners])

class Mesh:
    def __init__(self):
        self.vertices = []
        self.faces = []

    def add_loop(self, vertices):
        ids = np.arange(len(vertices)) + len(self.vertices)
        self.vertices.extend(vertices)
        return ids

    def span(self, ring_a, ring_b):
        for a, b, c, d in zip(ring_a, np.roll(ring_a, -1), np.roll(ring_b, -1), ring_b):
            self.faces.extend([(a, b, c), (a, c, d)])

    def cap(self, outlines, loops):
        xy = np.concatenate(outlines)
        ends = np.cumsum([len(loop) for loop in loops], dtype='uint32')
        if not Polygon(outlines[0], outlines[1:]).is_valid:
            raise ValueError('invalid end face')
        faces = mapbox_earcut.triangulate_float64(xy, ends).reshape(-1, 3)
        self.faces.extend(np.concatenate(loops)[faces])

    def export(self, name):
        m = trimesh.Trimesh(vertices=np.asarray(self.vertices) @ G.T + O,
                            faces=np.asarray(self.faces), process=False)
        m.fix_normals()
        assert m.is_watertight and m.is_winding_consistent
        assert len(m.split()) == 1 and m.area_faces.min() > 1e-5
        m.export(OUT / f'{name}.ply')
        print(name, len(m.vertices), len(m.faces), 'Euler', m.euler_number, 'vol', round(m.volume))
        return m

def face_xyz(xy, depth):
    return A + depth * D + xy @ plane

def flange_layer(m, depth, radii):
    profiles = [plate, *fasteners, bore + radii[:, None] * directions]
    ids = [m.add_loop(face_xyz(profile, depth)) for profile in profiles]
    m.cap(profiles, ids)
    return ids

def section(center, axis, radii, reference=U):
    u = unit(reference - axis * (reference @ axis))
    v = np.cross(u, axis)
    return center + np.broadcast_to(radii, n)[:, None] * (directions @ np.stack([u, v]))

m = Mesh()
seat_rings = flange_layer(m, seat, opening_r)
exit_rings = flange_layer(m, exit_face, neck_r)
for a, b in zip(seat_rings[:-1], exit_rings[:-1]):
    m.span(a, b)
inner, outer = seat_rings[-1], exit_rings[-1]
inner_at_exit = m.add_loop(face_xyz(bore + opening_r[:, None] * directions, exit_face))
m.span(inner, inner_at_exit)
inner = inner_at_exit
face_pt = face_xyz(bore[None, :], exit_face)[0]
neck_axis = unit([-1., .003, .195])
clamp_axis = unit([-1., -.017, .17])
clamp_pt = np.array([429., 320.6, -188.7])

# Progressively remove the combined opening's upper wastegate extension
# while the downstream circular leg aligns with the scanned neck.
for x, y, z, mix, radius, axis in [
    (face_pt[0] - 1.2, face_pt[1], face_pt[2], .0, 32., -D),
    (498., 320.5, -190.5, .08, 34., neck_axis),
    (490., 320.65, -191., .23, 34., neck_axis),
    (482., 320.72, -191.6, .43, 35., neck_axis),
    (474., 320.81, -192.1, .70, 34.5, neck_axis),
    (468., 320.91, -191.6, .88, 34.6, neck_axis),
    (463., 320.84, -190.1, 1., 31.5, neck_axis),
    (458., 320.76, -188.9, 1., 29.7, neck_axis),
    (453., 320.69, -187.9, 1., 29.4, neck_axis),
    (448., 320.65, -186.9, 1., 29.3, neck_axis),
    (444., 320.58, -186.45, 1., 29.7, neck_axis),
    (441., 320.48, -186.4, 1., 32., clamp_axis),
    (438., 320.45, -187.15, 1., 35., clamp_axis),
    (435., 320.50, -187.68, 1., 36.5, clamp_axis),
    (432., 320.55, -188.19, 1., 38.9, clamp_axis),
    (430., 320.58, -188.53, 1., 40., clamp_axis),
    (428., 320.62, -188.53, 1., 40., clamp_axis),
    (426., 320.65, -188.06, 1., 38.6, clamp_axis),
    (423., 320.74, -187.35, 1., 35., clamp_axis),
    (420., 320.95, -186.25, 1., 33.6, unit([-.997, -.045, .167])),
    (416.5, 321.36, -184.5, 1., 32.3, bend_d),
    (*bend_pt, 1., 32.10, bend_d),
]:
    center = np.array([x, y, z])
    outer_radius = (1-mix)*neck_r + mix*radius
    inner_radius = (1-mix)*opening_r + mix*min(radius-1.8, 32.7)
    reference = np.array([0., 1., 0.]) if x <= 416.5 else U
    new_outer = m.add_loop(section(center, axis, outer_radius, reference))
    new_inner = m.add_loop(section(center, axis, inner_radius, reference))
    m.span(outer, new_outer)
    m.span(inner, new_inner)
    outer, inner = new_outer, new_inner
m.span(outer, inner)
adapter = m.export('Adapter')

# Separate annular V-band profile, with the two flange shoulders
# nested within the inner channel.
clamp = Mesh()
cross_section = [
    (-7.4, 38.75), (-7.4, 42.6), (-6.8, 44.7), (-5.7, 45.7),
    (5.7, 45.7), (6.8, 44.7), (7.4, 42.6), (7.4, 38.2),
    (5.1, 38.1), (2.0, 41.2), (-2.0, 41.2), (-5.1, 39.35),
]
loops = [clamp.add_loop(section(clamp_pt + s * clamp_axis, clamp_axis, r)) for s, r in cross_section]
for a, b in zip(loops, loops[1:] + loops[:1]):
    clamp.span(a, b)
clamp.export('Clamp')

bend = trimesh.load_mesh('exhaust05/Bend.ply', process=False)
distances = np.linalg.norm(adapter.vertices[outer][:, None] - bend.vertices[:96][None, :], axis=2)
print('bend mouth maximum nearest vertex mismatch', distances.min(axis=1).max())
p0 = face_xyz(bore[None, :], seat)[0]
print('vehicle opening center, seat', p0, 'vehicle center, outlet joint', clamp_pt,
      'projected spacing mm', (p0-clamp_pt) @ D)
